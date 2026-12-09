#!/usr/bin/env bash
# Reproduce deckfix's re-SFT on one 8-GPU node in Halo's image (public.ecr.aws/whitecircle/halo:hopper-1.3.0 on H100),
# from the repository root:
#   bash deckfix/train.sh [--rebuild] [--config deckfix/sft/resft-lora.yaml] [--out DIR]
# The training rows (deck rows and replay rows, mixed) come from the published dataset at a pinned revision, checked
# against the sha256 in deckfix/splits/sft.json. --rebuild regenerates the deck rows instead with OPM Flow (installed
# by eval/install_opm.sh, as root) and checks them against the committed manifests; the replay rows, base Lightning's
# sampled answers, cannot be regenerated, so it downloads those by hash and mixes them as replay.py does.
# Training is Halo's LoRA SFT under torchrun; checkpoints and logs go to DIR, outside the repository.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
HF_DATASET="awojinrin/deckfix"        # the published dataset's id
HF_REVISION="590f27560e557d6f21deae48e9602f59680693d3"       # its commit, so a later push cannot change what trains
CONFIG=deckfix/sft/resft-lora.yaml REBUILD=0 OUT=${HALO_DATA_ROOT:-/tmp}/deckfix-train
while [ $# -gt 0 ]; do
  case "$1" in
    --rebuild) REBUILD=1; shift ;;
    --config) CONFIG=$2; shift 2 ;;
    --out) OUT=$2; shift 2 ;;
    *) echo "train.sh: unknown argument $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT/data/sft/rationale"
ROWS="$OUT/data/sft/rationale/train+replay.jsonl"

fetch() {  # fetch NAME: sft/NAME.jsonl of the published dataset, checked against the manifest
  [ -n "$HF_DATASET" ] && [ -n "$HF_REVISION" ] || { echo "train.sh: the dataset is not published yet" >&2; exit 1; }
  local file="$OUT/data/sft/$1.jsonl" want
  curl -fsSL "https://huggingface.co/datasets/$HF_DATASET/resolve/$HF_REVISION/sft/$1.jsonl" -o "$file"
  want=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))[sys.argv[2]]["sha256"])' \
    "$HERE/splits/sft.json" "$1")
  [ "$(sha256sum "$file" | cut -d' ' -f1)" = "$want" ] || { echo "train.sh: $file differs from the manifest" >&2; exit 1; }
}

T0=$(date +%s)
if [ "$REBUILD" = 1 ]; then
  export DECKFIX_DEPS=${DECKFIX_DEPS:-/opt/deckfix_deps}
  bash "$HERE/eval/install_opm.sh"
  (cd "$HERE/src" && export DECKFIX_DATA="$OUT/data" RUN_ROOT="$OUT/runs" PYTHONPATH="$DECKFIX_DEPS" \
     DECKFIX_POOL=${DECKFIX_POOL:-$(nproc)} && python3 dataset.py rebuild train && python3 sft.py rebuild train)
  fetch replay
  (cd "$HERE/src" && DECKFIX_DATA="$OUT/data" PYTHONPATH="$DECKFIX_DEPS" python3 replay.py mix)
else
  fetch rationale/train+replay
fi
echo "train.sh: training rows ready and checked after $(( $(date +%s) - T0 )) s" >&2

# The recipe reads /data and writes /ckpt on Modal; here both move under DIR.
sed -e "s#^dataset: .*#dataset: $ROWS#" -e "s#^output_dir: /ckpt/#output_dir: $OUT/#" "$REPO/$CONFIG" > "$OUT/sft.yaml"
cd "$REPO"
torchrun --nproc_per_node=8 scripts/training/sft.py "$OUT/sft.yaml" 2>&1 | tee "$OUT/train.log"
