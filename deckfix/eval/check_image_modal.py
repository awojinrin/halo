"""Check eval.sh's grader inside Halo's vLLM 1.3.0 image on a Modal CPU container, no GPU and no model.

Runs install_opm.sh as root there, timed, then grades a model's cached answers on test and hard with that OPM Flow
and prints the score, to compare with the same answers graded on the dev host.
  DECKFIX_CHECK_MODEL=vllm-lightning-sft-e2-nothink modal run eval/check_image_modal.py   # from deckfix/
"""
import os
import subprocess
import time

import modal

MODEL = os.environ.get("DECKFIX_CHECK_MODEL", "vllm-lightning-sft-e2-nothink")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REMOTE = "/deckfix"
MODAL_DEPS = "/opt/modal_deps"

image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0")
    .entrypoint([])
    .run_commands('command -v python || ln -s "$(command -v python3)" /usr/local/bin/python',
                  f"python -m pip install --no-cache-dir --target {MODAL_DEPS} modal=={modal.__version__}")
    .env({"PYTHONPATH": "/opt/vllm_patches:/opt/nccl_compat:" + MODAL_DEPS, "DECKFIX_CHECK_MODEL": MODEL})
)
for sub in ("src", "eval", "data/test", "data/hard", "decks", "splits", f"results/raw/{MODEL}"):
    image = image.add_local_dir(os.path.join(ROOT, sub), f"{REMOTE}/{sub}",
                                ignore=["**/__pycache__/**"])
app = modal.App("deckfix-image-check")


def _sh(cmd: str, env: dict | None = None) -> str:
    p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, env={**os.environ, **(env or {})})
    out = p.stdout + p.stderr
    if p.returncode:
        raise RuntimeError(f"`{cmd}` exited {p.returncode}:\n{out[-4000:]}")
    return out


@app.function(image=image, cpu=8, memory=16384, timeout=1800)
def check() -> str:
    report = [_sh("id -un; . /etc/os-release; echo $PRETTY_NAME; nproc; python3 --version")]
    t0 = time.time()
    report.append(_sh(f"bash {REMOTE}/eval/install_opm.sh"))
    report.append(f"install_opm.sh: {time.time() - t0:.0f} s")
    deps = {"PYTHONPATH": "/opt/deckfix_deps"}
    report.append(_sh("dpkg -l | grep -E 'ibverbs|rdma'; ldconfig -p | grep -E 'librdmacm.so.1|libibverbs.so.1'"))
    report.append(_sh("python3 -c 'import numpy, opm, opm.io.ecl; print(\"numpy\", numpy.__version__, numpy.__file__);"
                      " print(\"opm\", opm.__file__)'", deps))
    t1 = time.time()
    env = {**deps, "DECKFIX_RESULTS": "/tmp/res", "RUN_ROOT": "/tmp/runs", "VLLM_BASE_URL": "http://127.0.0.1:9/v1"}
    _sh(f"mkdir -p /tmp/res/raw && cp -r {REMOTE}/results/raw/{MODEL} /tmp/res/raw/")
    out = _sh(f"cd {REMOTE}/src && python3 pilot.py eval {MODEL} --split test,hard --concurrency 8 "
              f"&& python3 pilot.py summary {MODEL} --split test,hard", env)
    report.append(out[-3000:])
    report.append(f"grading: {time.time() - t1:.0f} s on {os.cpu_count()} CPUs")
    return "\n".join(report)


@app.local_entrypoint()
def main() -> None:
    print(check.remote())
