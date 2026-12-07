"""LoRA SFT and offline GRPO of Nemotron 3.5 Lightning on Modal, with Halo's ep8 recipes on one 8xH100 node.

  modal run sft_modal.py::doctor                  one H100: host arch, driver, and the image's GPU stack (cents)
  DECKFIX_SFT_CONFIG=sft/full-lora.yaml DECKFIX_SFT_DATA=<jsonl> modal run sft_modal.py::check_config   CPU only
  DECKFIX_SFT_CONFIG=sft/full-lora.yaml DECKFIX_SFT_DATA=<jsonl> DECKFIX_SFT_TIMEOUT_MIN=24 modal run sft_modal.py::train
  DECKFIX_SFT_CONFIG=sft/resft-lora.yaml DECKFIX_SFT_DATA=<jsonl> DECKFIX_SFT_TIMEOUT_MIN=30 modal run sft_modal.py::train
  DECKFIX_SFT_CONFIG=sft/resft-lora-1epoch.yaml DECKFIX_SFT_DATA=<jsonl> DECKFIX_SFT_TIMEOUT_MIN=18 modal run sft_modal.py::train
  DECKFIX_TRAIN_SCRIPT=scripts/training/grpo/offline.py DECKFIX_SFT_CONFIG=grpo/grpo-lora.yaml
    DECKFIX_SFT_DATA=<jsonl> DECKFIX_SFT_TIMEOUT_MIN=<min> modal run sft_modal.py::train   (also ::check_config)
Runs Halo's published Hopper image with this repo's halo/ and scripts/ in place of the image's copy. The base weights
come from the deckfix-hf-cache volume; checkpoints go to the deckfix-ckpt volume, never to git. A folded save
(merge_expert_lora_on_save) is a servable checkpoint: serve_modal.py serves it with DECKFIX_SERVE_CKPT.
"""
import os
import subprocess
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parent.parent
IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"  # uv.lock is unchanged since 1.3.0, so its stack fits this code
MODAL_DEPS = "/opt/modal_deps"
DRIVER_FLOOR = 580
GPUS = 8
# hard cap on the 8-GPU container, at about $0.56/min (8 GPUs, 16 cores, 128 GiB): 25 min is about $14
TRAIN_TIMEOUT_S = int(os.environ.get("DECKFIX_SFT_TIMEOUT_MIN", "25")) * 60
CONFIG = os.environ.get("DECKFIX_SFT_CONFIG", "sft/smoke-lora.yaml")
DATA = os.environ.get("DECKFIX_SFT_DATA", "")
SCRIPT = os.environ.get("DECKFIX_TRAIN_SCRIPT", "scripts/training/sft.py")

image = (
    modal.Image.from_registry(IMAGE)
    .entrypoint([])
    # Modal's runtime packages go in their own folder, so they never replace one the image's stack was built against
    .run_commands(f"python -m pip install --no-cache-dir --target {MODAL_DEPS} modal=={modal.__version__}",
                  "rm -rf /workspace/halo /workspace/scripts")
    .env({"HF_HOME": "/hf", "PYTHONPATH": MODAL_DEPS, "HALO_DATA_ROOT": "/tmp/halo", "DECKFIX_TRAIN_SCRIPT": SCRIPT})
    .add_local_dir(REPO / "halo", "/workspace/halo", copy=True, ignore=["**/__pycache__"])
    .add_local_dir(REPO / "scripts", "/workspace/scripts", copy=True, ignore=["**/__pycache__"])
    .add_local_file(Path(__file__).parent / CONFIG, "/workspace/sft.yaml", copy=True)
)
if DATA:
    image = image.add_local_file(DATA, "/data/train.jsonl", copy=True)
hf_cache = modal.Volume.from_name("deckfix-hf-cache", create_if_missing=True)
ckpt = modal.Volume.from_name("deckfix-ckpt", create_if_missing=True)
app = modal.App("deckfix-sft")

def _halo_env() -> dict:
    """The container's environment without PYTHONPATH, which holds only Modal's runtime packages; Modal's newer
    protobuf there breaks wandb's import, which Halo's scripts load."""
    return {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}


DOCTOR = r"""
import platform, torch
print("arch", platform.machine())
print("torch", torch.__version__, "cuda", torch.version.cuda, "available", torch.cuda.is_available())
print("device", torch.cuda.get_device_name(0), "capability", torch.cuda.get_device_capability(0))
import deep_ep, causal_conv1d, flash_attn, flash_attn_interface, halo, wandb, trl
print("imports ok: deep_ep, causal_conv1d, flash_attn (FA2), flash_attn_interface (FA3), halo from", halo.__file__)
"""


@app.function(image=image, gpu="H100", timeout=600)
def doctor() -> None:
    """What `whitehalo doctor` checks that applies inside a container: x86_64, driver R580+, a Hopper GPU, and that the
    image's GPU packages and this repo's halo import."""
    driver = subprocess.run(["nvidia-smi", "--query-gpu=driver_version,name,memory.total", "--format=csv,noheader"],
                            capture_output=True, text=True, check=True).stdout.strip()
    print("nvidia-smi:", driver)
    major = int(driver.split(",")[0].split(".")[0])
    print(f"driver R{major}: {'meets' if major >= DRIVER_FLOOR else 'BELOW'} Halo's R{DRIVER_FLOOR} floor")
    subprocess.run(["python", "-c", DOCTOR], check=True, cwd="/workspace", env=_halo_env())
    subprocess.run("df -h /dev/shm /tmp | tail -2; ulimit -l; nproc; free -g | head -2", shell=True, check=False)


CHECK_CONFIG = r"""
import os
from trl import SFTConfig
from halo.configs.grpo_offline import OfflineGRPOConfig, OfflineGRPOScriptArguments
from halo.configs.parallelism_arguments import ParallelismArguments
from halo.configs.parser import HaloArgumentParser
from halo.configs.script_arguments import ModelArguments
from halo.configs.sft import SFTScriptArguments
script = os.environ["DECKFIX_TRAIN_SCRIPT"]
grpo = script.endswith("grpo/offline.py")
classes = (OfflineGRPOScriptArguments, OfflineGRPOConfig) if grpo else (SFTScriptArguments, SFTConfig)
parser = HaloArgumentParser((*classes, ModelArguments, ParallelismArguments))
args, cfg, model, dist = parser.parse_dict(parser.load_values(["sft.yaml", "--use_cpu=true"]))  # bf16 needs a GPU
import importlib.util
spec = importlib.util.spec_from_file_location("train_script", script)
spec.loader.exec_module(importlib.util.module_from_spec(spec))  # every import the script makes, before any GPU
print(script, "config parses: max_steps", cfg.max_steps, "epochs", cfg.num_train_epochs, "ep", dist.expert_parallel_size,
      "lora_r", model.lora_r, "save", cfg.save_strategy, cfg.save_steps,
      *(("kl_beta", cfg.kl_beta, "lengths", cfg.max_prompt_length, cfg.max_completion_length) if grpo else
        ("max_length", cfg.max_length, "packing", cfg.packing)))
# which steps save, through transformers' own flow callback, for a few lengths of run
from transformers.trainer_callback import DefaultFlowCallback, TrainerControl, TrainerState
for total in ([cfg.max_steps] if cfg.max_steps > 0 else [int(cfg.num_train_epochs) * e for e in (90, 120, 160)]):
    state = TrainerState()
    state.max_steps = total
    state.compute_steps(cfg, total)
    saves = []
    for step in range(1, total + 1):
        state.global_step, control = step, TrainerControl()
        DefaultFlowCallback().on_step_end(cfg, state, control)
        saves += [step] * control.should_save
    print(f"  {total} steps: saves at {saves}")
"""


@app.function(image=image, timeout=600)
def check_config() -> None:
    """Parse the training YAML as the script will and import the script, on a CPU container: an unknown key or a
    broken import fails here, not on the 8-GPU node."""
    subprocess.run(["python", "-c", CHECK_CONFIG], check=True, cwd="/workspace", env=_halo_env())


CHECK_RENDER = r"""
import json
from datasets import load_dataset
from transformers import AutoTokenizer
from halo.data.pipeline.text_rows import build_chat_row_processor
tok = AutoTokenizer.from_pretrained("nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16")
ds = load_dataset("json", data_files="/data/train.jsonl", split="train")  # one Arrow schema over every row, as Halo
eos = frozenset({tok.convert_tokens_to_ids("<|im_end|>"), tok.eos_token_id})
process = build_chat_row_processor(tok, 16384, "prompt", tools_field="tools", eos_token_ids=eos)

def kind(r):
    last = r["prompt"][-1]
    if not r["id"].startswith("replay_"):
        return "deck"
    return ("tool call, " if last.get("tool_calls") else "") + ("thinking" if last.get("reasoning_content") else "no thinking")

seen, bad = {}, 0
for r in ds:
    k = kind(r)
    seen[k] = seen.get(k, 0) + 1
    ids = process(r)["input_ids"]
    text = tok.decode(ids)
    tools = json.loads(r["tools"]) if r.get("tools") else None
    msgs = [{k2: v for k2, v in m.items() if v is not None} for m in r["prompt"][:-1]]
    think = bool(r["prompt"][-1].get("reasoning_content"))
    gen = tok.apply_chat_template(msgs, tools=tools, add_generation_prompt=True, tokenize=False, enable_thinking=think)
    ok = text.startswith(gen)
    bad += not ok
    if seen[k] == 1 or not ok:
        print(f"--- {k}: {len(ids)} tokens; extends the thinking-{'on' if think else 'off'} generation prompt: {ok}")
        print("generation prompt ends:", repr(gen[-60:]))
        print("trained turn starts:  ", repr(text[len(gen):len(gen) + 240]) if ok else repr(text[-600:]))
        print("row ends:             ", repr(text[-120:]))
print("rows per kind:", seen, "| rows not extending their generation prompt:", bad)
"""


@app.function(image=image, timeout=900, volumes={"/hf": hf_cache})
def check_render() -> None:
    """Render every row of DECKFIX_SFT_DATA with Halo's chat render and tokenizer, on a CPU container: each row must
    extend the generation prompt of its own thinking mode, with its reasoning and tool calls in the trained turn."""
    subprocess.run(["python", "-c", CHECK_RENDER], check=True, cwd="/workspace", env=_halo_env())


@app.function(image=image, gpu=f"H100:{GPUS}", volumes={"/hf": hf_cache, "/ckpt": ckpt}, timeout=TRAIN_TIMEOUT_S,
              cpu=16, memory=128 * 1024, max_containers=1, retries=0)  # lazy EP load: ~4 GiB host RAM a rank
def train() -> None:
    """Halo's LoRA SFT (or DECKFIX_TRAIN_SCRIPT) under torchrun on the node's 8 GPUs; the checkpoint lands on the
    deckfix-ckpt volume."""
    if not Path("/data/train.jsonl").exists():
        raise SystemExit("no training rows: set DECKFIX_SFT_DATA to a jsonl file when running this")
    subprocess.run("nvidia-smi --query-gpu=index,driver_version,memory.used --format=csv,noheader; nvidia-smi topo -m",
                   shell=True, check=False)
    try:
        subprocess.run(["torchrun", f"--nproc_per_node={GPUS}", SCRIPT, "sft.yaml"],
                       cwd="/workspace", check=True, env=_halo_env())
    finally:
        ckpt.commit()
    subprocess.run("du -sh /ckpt/* && ls /ckpt/*/*", shell=True, check=False)
