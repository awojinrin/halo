"""Serve base Nemotron 3.5 Lightning (BF16) with vLLM on one Modal H100, for `pilot.py eval vllm-lightning-base`.

Runs Halo's published vLLM image with the Nemotron-H serving flags, so the server enforces `thinking_token_budget`.
`modal serve serve_modal.py` keeps it up only while the command runs; the server takes requests with VLLM_API_KEY.
"""
import subprocess

import modal

MODEL = "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16"
SERVED_NAME = "lightning-base"
PORT = 8000
MAX_MODEL_LEN = 40960  # a ~3k-token prompt plus the 32,768-token output cap

image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0")
    .entrypoint([])
    .env({"HF_HOME": "/hf"})
)
hf_cache = modal.Volume.from_name("deckfix-hf-cache", create_if_missing=True)
app = modal.App("deckfix-vllm")


@app.function(image=image, gpu="H100", volumes={"/hf": hf_cache}, timeout=3600, scaledown_window=300,
              secrets=[modal.Secret.from_local_environ(["VLLM_API_KEY"])])
@modal.concurrent(max_inputs=32)
@modal.web_server(port=PORT, startup_timeout=1800)
def serve() -> None:
    subprocess.Popen([
        "vllm", "serve", MODEL, "--served-model-name", SERVED_NAME, "--host", "0.0.0.0", "--port", str(PORT),
        "--moe-backend", "triton", "--reasoning-parser", "nemotron_v3", "--mamba-ssm-cache-dtype", "float32",
        "--max-model-len", str(MAX_MODEL_LEN), "--gpu-memory-utilization", "0.92",
    ])  # vLLM reads VLLM_API_KEY from the environment and refuses requests without it
