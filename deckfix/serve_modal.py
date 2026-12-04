"""Serve Nemotron 3.5 Lightning (BF16) with vLLM on one Modal H100, for `pilot.py eval vllm-lightning-base`.

The base release by default. DECKFIX_SERVE_CKPT=<dir on the deckfix-ckpt volume> serves a trained checkpoint instead,
under DECKFIX_SERVED_NAME, with the release's tokenizer.

Runs Halo's published vLLM image with the Nemotron-H serving flags, so the server enforces `thinking_token_budget`.
`modal serve serve_modal.py` keeps it up only while the command runs; the server takes requests with VLLM_API_KEY.
One container at most, taking as many requests as vLLM batches; it exits after MAX_CONTAINER_S whatever the client does.
"""
import os
import signal
import subprocess
import threading

import modal

BASE = "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16"
CKPT = os.environ.get("DECKFIX_SERVE_CKPT", "")
MODEL = f"/ckpt/{CKPT}" if CKPT else BASE
SERVED_NAME = os.environ.get("DECKFIX_SERVED_NAME", "lightning-base")
PORT = 8000
MAX_MODEL_LEN = 40960  # a ~3k-token prompt plus the 32,768-token output cap
MAX_NUM_SEQS = int(os.environ.get("DECKFIX_MAX_NUM_SEQS", "64"))  # general.py's short answers batch wider (256)
# hard cap on one container's life (32 min is about $2.2 of H100 time), so a lost client can't leave it up
MAX_CONTAINER_S = int(os.environ.get("DECKFIX_MAX_CONTAINER_MIN", "32")) * 60
VLLM_PYTHONPATH = "/opt/vllm_patches:/opt/nccl_compat"  # the image's own PYTHONPATH, which loads its vLLM patches
MODAL_DEPS = "/opt/modal_deps"

image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0")
    .entrypoint([])
    # Modal runs its runtime on the image's interpreter, which it looks for as `python`; the image names it `python3`.
    # The runtime's packages go in their own folder so they never replace a package vLLM was built against.
    .run_commands('command -v python || ln -s "$(command -v python3)" /usr/local/bin/python',
                  f"python -m pip install --no-cache-dir --target {MODAL_DEPS} modal=={modal.__version__}")
    # the container reads what to serve from here, as it does not see the launching shell's environment
    .env({"HF_HOME": "/hf", "PYTHONPATH": f"{VLLM_PYTHONPATH}:{MODAL_DEPS}", "DECKFIX_SERVE_CKPT": CKPT,
          "DECKFIX_SERVED_NAME": SERVED_NAME, "DECKFIX_MAX_NUM_SEQS": str(MAX_NUM_SEQS),
          "DECKFIX_MAX_CONTAINER_MIN": str(MAX_CONTAINER_S // 60)})
)
hf_cache = modal.Volume.from_name("deckfix-hf-cache", create_if_missing=True)
ckpt = modal.Volume.from_name("deckfix-ckpt", create_if_missing=True)
app = modal.App("deckfix-vllm")


# max_containers=1 and max_inputs=MAX_NUM_SEQS: requests past vLLM's batch queue on the one H100 instead of starting
# a second one. timeout bounds each request; scaledown_window stops an idle container.
@app.function(image=image, gpu="H100", volumes={"/hf": hf_cache, "/ckpt": ckpt}, timeout=1200, scaledown_window=120,
              max_containers=1, secrets=[modal.Secret.from_local_environ(["VLLM_API_KEY"])])
@modal.concurrent(max_inputs=MAX_NUM_SEQS)
@modal.web_server(port=PORT, startup_timeout=1800)
def serve() -> None:
    proc = subprocess.Popen([
        "vllm", "serve", MODEL, "--served-model-name", SERVED_NAME, "--tokenizer", BASE, "--host", "0.0.0.0", "--port", str(PORT),
        "--moe-backend", "triton", "--reasoning-parser", "nemotron_v3", "--mamba-ssm-cache-dtype", "float32",
        # the Nemotron-H family's tool parser, for general.py's tool-calling suite; requests without tools skip it
        "--enable-auto-tool-choice", "--tool-call-parser", "qwen3_coder",
        "--max-model-len", str(MAX_MODEL_LEN), "--gpu-memory-utilization", "0.92",
        # each decode sequence holds one Mamba cache block, and one H100 fits 919 beside the weights
        "--max-num-seqs", str(MAX_NUM_SEQS),
    ], env={**os.environ, "PYTHONPATH": VLLM_PYTHONPATH})  # vLLM reads VLLM_API_KEY and refuses requests without it

    def end_container() -> None:
        proc.send_signal(signal.SIGTERM)
        os._exit(1)
    threading.Timer(MAX_CONTAINER_S, end_container).start()
