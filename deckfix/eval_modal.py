"""Run the submission's eval command as the judges will, on one Modal H100, from a clean checkout.

  modal run deckfix/eval_modal.py --model <hub id> --seed 0 [--thinking both|on|off]
The repository at HEAD (`git archive`, so nothing uncommitted) is unpacked in Halo's vLLM 1.3.0 image, and
`bash deckfix/eval/eval.sh` runs there as root with no HF cache: OPM installs from the network and the model downloads
by its hub id. HF_TOKEN from the Modal secret `huggingface` reads a private repo. The results land in
DECKFIX_RESULTS (default deckfix/results/e2e/) on this machine.
"""
import io
import os
import subprocess
import tarfile
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("DECKFIX_RESULTS", REPO / "deckfix" / "results" / "e2e"))
IMAGE_PYTHONPATH = "/opt/vllm_patches:/opt/nccl_compat"  # the image's own, restored for eval.sh
MODAL_DEPS = "/opt/modal_deps"
# hard cap on the container, at about $0.069/min: 75 min is about $5.2
TIMEOUT_S = int(os.environ.get("DECKFIX_EVAL_TIMEOUT_MIN", "75")) * 60

image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0")
    .entrypoint([])
    .run_commands('command -v python || ln -s "$(command -v python3)" /usr/local/bin/python',
                  f"python -m pip install --no-cache-dir --target {MODAL_DEPS} modal=={modal.__version__}")
    .env({"PYTHONPATH": f"{IMAGE_PYTHONPATH}:{MODAL_DEPS}"})
)
app = modal.App("deckfix-eval-e2e")


@app.function(image=image, gpu="H100", timeout=TIMEOUT_S,
              secrets=[modal.Secret.from_name("huggingface")])
def run(archive: bytes, model: str, seed: int, thinking: str) -> dict:
    tarfile.open(fileobj=io.BytesIO(archive)).extractall("/workspace", filter="data")
    env = {**os.environ, "PYTHONPATH": IMAGE_PYTHONPATH}
    proc = subprocess.run(["bash", "deckfix/eval/eval.sh", "--model", model, "--seed", str(seed),
                           "--thinking", thinking], cwd="/workspace", env=env, capture_output=True, text=True)
    files = {p.name: p.read_text() for p in Path("/tmp/deckfix-eval").glob("*") if p.is_file()}
    return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr[-20000:], "files": files}


@app.local_entrypoint()
def main(model: str, seed: int = 0, thinking: str = "both") -> None:
    archive = subprocess.run(["git", "archive", "HEAD"], cwd=REPO, capture_output=True, check=True).stdout
    result = run.remote(archive, model, seed, thinking)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in result["files"].items():
        (OUT / name).write_text(text)
    (OUT / "eval.sh.stderr").write_text(result["stderr"])
    print(result["stdout"])
    print(f"eval.sh exit {result['returncode']}; files in {OUT}")
