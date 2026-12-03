#!/usr/bin/env bash
# Score one model on deckfix's frozen eval (test + hard, 160 decks), graded with OPM Flow. Runs in Halo's vLLM 1.3.0
# image (public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0) on one GPU, as root:
#   bash deckfix/eval/eval.sh --model <hub id or local path> --seed <int> [--thinking both|on|off] [--out DIR]
# It installs the pinned OPM Flow (install_opm.sh), serves the model with vLLM unless VLLM_SERVER_URL names a running
# server, asks every deck at temperature 1.0 and top_p 0.95 with a per-request seed derived from --seed and the deck's
# id, grades each answer with OPM Flow and prints one JSON line per thinking mode, then a final line with each mode's
# score. The score is decks handled correctly: a faulty deck fixed or a healthy deck kept, over all 160.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SRC="$HERE/../src"
BASE=nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16
MODEL=$BASE SEED=0 THINKING=both OUT=/tmp/deckfix-eval
while [ $# -gt 0 ]; do
  case "$1" in
    --model) MODEL=$2; shift 2 ;;
    --seed) SEED=$2; shift 2 ;;
    --thinking) THINKING=$2; shift 2 ;;
    --out) OUT=$2; shift 2 ;;
    *) echo "eval.sh: unknown argument $1" >&2; exit 2 ;;
  esac
done
case "$THINKING" in both|on|off) ;; *) echo "eval.sh: --thinking is both, on or off" >&2; exit 2 ;; esac
export DECKFIX_DEPS=${DECKFIX_DEPS:-/opt/deckfix_deps}
mkdir -p "$OUT"
T0=$(date +%s)
bash "$HERE/install_opm.sh" >&2
echo "eval.sh: OPM ready after $(( $(date +%s) - T0 )) s" >&2

SERVED=deckfix
if [ -z "${VLLM_SERVER_URL:-}" ]; then
  # The serving flags of Halo's Nemotron-H recipe, on the release's tokenizer and chat template for every model.
  # 40,960 tokens hold a ~3k-token prompt and the 32,768-token output cap; 64 sequences fit one H100 with the
  # Mamba cache beside the weights.
  vllm serve "$MODEL" --served-model-name "$SERVED" --tokenizer "$BASE" --host 127.0.0.1 --port 8000 \
    --moe-backend triton --reasoning-parser nemotron_v3 --mamba-ssm-cache-dtype float32 \
    --max-model-len 40960 --max-num-seqs 64 --gpu-memory-utilization 0.92 > "$OUT/vllm.log" 2>&1 &
  VLLM_PID=$!
  trap 'kill $VLLM_PID 2>/dev/null || true' EXIT
  VLLM_SERVER_URL=http://127.0.0.1:8000
  for _ in $(seq 1 360); do  # up to 30 minutes: the 60 GB download, the load and the warm-up
    curl -sf "$VLLM_SERVER_URL/health" > /dev/null && break
    kill -0 $VLLM_PID 2>/dev/null || { echo "eval.sh: vllm serve exited" >&2; tail -40 "$OUT/vllm.log" >&2; exit 1; }
    sleep 5
  done
  curl -sf "$VLLM_SERVER_URL/health" > /dev/null || { echo "eval.sh: vLLM not healthy after 30 min" >&2; exit 1; }
else
  SERVED=$(curl -sf "${VLLM_SERVER_URL%/}/v1/models" | python3 -c 'import json, sys; print(json.load(sys.stdin)["data"][0]["id"])')
fi
echo "eval.sh: serving $SERVED after $(( $(date +%s) - T0 )) s" >&2

ROUTES=()
[ "$THINKING" != off ] && ROUTES+=("vllm-$SERVED@$SEED")
[ "$THINKING" != on ] && ROUTES+=("vllm-$SERVED-nothink@$SEED")
cd "$SRC"
export VLLM_BASE_URL="${VLLM_SERVER_URL%/}/v1" DECKFIX_RESULTS="$OUT" RUN_ROOT="$OUT/runs" PYTHONPATH="$DECKFIX_DEPS"
python3 pilot.py eval "${ROUTES[@]}" --split test,hard --concurrency 64 > "$OUT/eval.log" 2>&1 \
  || { tail -40 "$OUT/eval.log" >&2; exit 1; }
python3 pilot.py summary "${ROUTES[@]}" --split test,hard | grep "^{" | tee "$OUT/summary.jsonl"
python3 -c 'import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
print(json.dumps(dict(model=sys.argv[2], seed=int(sys.argv[3]), minutes=round(float(sys.argv[4]) / 60, 1),
                      scores={("thinking_off" if r["model"].split("@")[0].endswith("-nothink") else "thinking_on"):
                              r["score"] for r in rows})))' \
  "$OUT/summary.jsonl" "$MODEL" "$SEED" "$(( $(date +%s) - T0 ))"
