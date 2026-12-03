#!/usr/bin/env bash
# Reproduce deckfix's re-SFT on one 8-GPU node in Halo's image (public.ecr.aws/whitecircle/halo:hopper-1.3.0 on H100),
# from the repository root:
#   bash deckfix/train.sh [--rebuild] [--config deckfix/sft/resft-lora.yaml] [--out DIR]
# The SFT rows come from the published dataset at a pinned revision, checked against the sha256 in
# deckfix/splits/sft.json. --rebuild regenerates them instead with OPM Flow (installed by eval/install_opm.sh, as
# root), checks every case file and the SFT file against the committed manifests, and stops on any difference.
# Training is Halo's LoRA SFT under torchrun; checkpoints and logs go to DIR, outside the repository.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
HF_DATASET=""        # the published dataset's id, filled in once it is public
HF_REVISION=""       # its commit, so a later push cannot change what trains
CONFIG=deckfix/sft/resft-lora.yaml REBUILD=0 OUT=${HALO_DATA_ROOT:-/tmp}/deckfix-train
while [ $# -gt 0 ]; do
  case "$1" in
    --rebuild) REBUILD=1; shift ;;
    --config) CONFIG=$2; shift 2 ;;
    --out) OUT=$2; shift 2 ;;
    *) echo "train.sh: unknown argument $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT/data"
ROWS="$OUT/data/sft/rationale/train.jsonl"
WANT=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["rationale/train"]["sha256"])' \
  "$HERE/splits/sft.json")
T0=$(date +%s)
if [ "$REBUILD" = 1 ]; then
  export DECKFIX_DEPS=${DECKFIX_DEPS:-/opt/deckfix_deps}
  bash "$HERE/eval/install_opm.sh"
  (cd "$HERE/src" && export DECKFIX_DATA="$OUT/data" RUN_ROOT="$OUT/runs" PYTHONPATH="$DECKFIX_DEPS" \
     DECKFIX_POOL=${DECKFIX_POOL:-$(nproc)} && python3 dataset.py rebuild train && python3 sft.py rebuild train)
else
  [ -n "$HF_DATASET" ] || { echo "train.sh: the dataset is not published yet; run with --rebuild" >&2; exit 1; }
  mkdir -p "$(dirname "$ROWS")"
  curl -fsSL "https://huggingface.co/datasets/$HF_DATASET/resolve/$HF_REVISION/rationale/train.jsonl" -o "$ROWS"
fi
GOT=$(sha256sum "$ROWS" | cut -d' ' -f1)
[ "$GOT" = "$WANT" ] || { echo "train.sh: $ROWS has sha256 $GOT, the manifest says $WANT" >&2; exit 1; }
echo "train.sh: SFT rows ready and checked after $(( $(date +%s) - T0 )) s" >&2

# The recipe reads /data and writes /ckpt on Modal; here both move under DIR.
sed -e "s#^dataset: .*#dataset: $ROWS#" -e "s#^output_dir: /ckpt/#output_dir: $OUT/#" "$REPO/$CONFIG" > "$OUT/sft.yaml"
cd "$REPO"
torchrun --nproc_per_node=8 scripts/training/sft.py "$OUT/sft.yaml" 2>&1 | tee "$OUT/train.log"
