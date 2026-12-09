"""Publish the submission's model and dataset to the HuggingFace Hub from a Modal CPU container.

  python hub_modal.py                 list what each repo would get, with sizes; no container, token or upload
  modal run hub_modal.py::dataset     create DATASET_REPO (private) and upload the SFT rows, cases, manifests and card
  modal run hub_modal.py::model       create MODEL_REPO (private) and upload the folded checkpoint and its card
  modal run hub_modal.py::prune       delete from MODEL_REPO every file MODEL_FILES and the card do not name
The token comes from the Modal secret `huggingface` (HF_TOKEN, a write token). The checkpoint uploads straight from the
deckfix-ckpt volume. Making a repo public is left to its owner, on the Hub.
"""
import fnmatch
import os
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parent.parent
HF_USER = "awojinrin"
MODEL_REPO = f"{HF_USER}/Nemotron-3.5-Lightning-30B-A3B-deckfix"
DATASET_REPO = f"{HF_USER}/deckfix"
CKPT = "lightning-lora-resft/checkpoint-326"
DATA = Path(os.environ.get("DECKFIX_DATA", Path.home() / "deckfix-data"))
# the servable checkpoint; the resume state (adapter, scheduler, trainer state, balancing biases) stays on the volume
MODEL_FILES = ["model-*-of-*.safetensors", "model.safetensors.index.json", "config.json", "generation_config.json",
               "tokenizer.json", "tokenizer_config.json", "chat_template.jinja"]
# repo path -> local source; eval splits (test, hard) live in the code repository, not here
DATASET_DIRS = {"sft": DATA / "sft", "cases/train": DATA / "train", "cases/val": DATA / "val",
                "splits": REPO / "deckfix" / "splits"}

image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub[hf_xet]==1.33.0")
for dest, src in DATASET_DIRS.items():
    image = image.add_local_dir(src, f"/upload/dataset/{dest}")
image = (image
         .add_local_file(REPO / "competition" / "hf-dataset-card.md", "/upload/dataset/README.md")
         .add_local_file(REPO / "competition" / "hf-model-card.md", "/upload/model-card.md"))
ckpt = modal.Volume.from_name("deckfix-ckpt")
app = modal.App("deckfix-hub", image=image, volumes={"/ckpt": ckpt})


@app.function(timeout=3600, secrets=[modal.Secret.from_name("huggingface")])
def dataset() -> None:
    from huggingface_hub import HfApi  # noqa: PLC0415  (installed only in the Modal image)
    api = HfApi()
    api.create_repo(DATASET_REPO, repo_type="dataset", private=True, exist_ok=True)
    commit = api.upload_folder(repo_id=DATASET_REPO, repo_type="dataset", folder_path="/upload/dataset",
                               commit_message="deckfix SFT rows, train and val cases, manifests and card")
    print(f"{DATASET_REPO} revision {commit.oid}")


@app.function(timeout=4 * 3600, secrets=[modal.Secret.from_name("huggingface")])
def model() -> None:
    from huggingface_hub import HfApi  # noqa: PLC0415  (installed only in the Modal image)
    api = HfApi()
    api.create_repo(MODEL_REPO, private=True, exist_ok=True)
    api.upload_large_folder(repo_id=MODEL_REPO, repo_type="model", folder_path=f"/ckpt/{CKPT}",
                            allow_patterns=MODEL_FILES)
    commit = api.upload_file(path_or_fileobj="/upload/model-card.md", path_in_repo="README.md", repo_id=MODEL_REPO,
                             commit_message="Model card")
    print(f"{MODEL_REPO} revision {commit.oid}")


@app.function(timeout=600, secrets=[modal.Secret.from_name("huggingface")])
def prune() -> None:
    from huggingface_hub import CommitOperationDelete, HfApi  # noqa: PLC0415  (installed only in the Modal image)
    api = HfApi()
    keep = [*MODEL_FILES, "README.md", ".gitattributes"]
    stray = [f for f in api.list_repo_files(MODEL_REPO) if not any(fnmatch.fnmatchcase(f, pat) for pat in keep)]
    if not stray:
        print(f"{MODEL_REPO}: nothing to prune")
        return
    commit = api.create_commit(MODEL_REPO, operations=[CommitOperationDelete(path_in_repo=f) for f in stray],
                               commit_message="Remove files outside the servable checkpoint")
    print(f"{MODEL_REPO}: removed {stray}; revision {commit.oid}")


if __name__ == "__main__":
    for dest, src in DATASET_DIRS.items():
        files = [p for p in src.rglob("*") if p.is_file()]
        print(f"{DATASET_REPO}: {dest}/: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
    entries = [e for e in ckpt.listdir(CKPT) if any(Path(e.path).match(pat) for pat in MODEL_FILES)]
    print(f"{MODEL_REPO}: {len(entries)} checkpoint files, {sum(e.size for e in entries) / 1e9:.1f} GB, plus the card")
