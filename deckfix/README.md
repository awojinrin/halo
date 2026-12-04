# deckfix: OPM Flow deck repair and audit

deckfix is the task and the grader for a Halo Competition `ft-nemotron` entry: post-train Nemotron 3.5 Lightning to repair and audit OPM Flow reservoir-simulation decks. A model reads a deck, its run log and the engineer's brief. It returns keyword-level edits. The grader applies them, runs the fixed deck through OPM Flow and checks the physics against a reference run.

It started as the Day-0 pilot, built before the competition, which tested three assumptions:

1. Which deck faults OPM Flow rejects, and which run silently.
2. Whether the grader passes the known-correct fix for every fault.
3. Whether a frontier model already catches silent faults.

The folder stands on its own: it imports nothing from Halo.

## Setup (WSL2 Ubuntu 24.04)

```bash
sudo add-apt-repository -y ppa:opm/ppa && sudo apt-get update
sudo apt-get install -y mpi-default-bin libopm-simulators-bin python3-venv
python3 -m venv ~/.venvs/halo && ~/.venvs/halo/bin/pip install opm numpy pandas
```

The pilot used OPM Flow 2026.10 (from the PPA) and the `opm` Python package 2026.10. System `python3` lacks `opm`, so run everything with `~/.venvs/halo/bin/python`.

## Run

Run these from `deckfix/src` inside WSL:

```bash
~/.venvs/halo/bin/python pilot.py check    # grade every case's ground-truth fix; all 33 must pass (no API calls)
~/.venvs/halo/bin/python pilot.py sort     # inject every fault variant into 4 base decks (~30 s on 12 cores)
~/.venvs/halo/bin/python pilot.py cases    # rebuild the 33-case test set
GEMINI_API_KEY=... ~/.venvs/halo/bin/python pilot.py eval gemini-3.8-flash gemma-4-26b-a4b-it
OPENROUTER_API_KEY=... ~/.venvs/halo/bin/python pilot.py eval nemotron-3.5-lightning
~/.venvs/halo/bin/python summarize.py gemini-3.8-flash nemotron-3.5-lightning   # one comparison table
~/.venvs/halo/bin/python summarize.py --split test,hard vllm-lightning-base qwen3.6-35b-a3b   # per split, to results/comparison_test+hard.md
```

From Windows Git Bash, run `export WSLENV=GEMINI_API_KEY:OPENROUTER_API_KEY:NVIDIA_API_KEY` first to pass the keys through to WSL. Keys come from environment variables only.

Simulation run directories go to `~/halo-pilot/runs`, which you can override with `RUN_ROOT`. Results go to `deckfix/results/`.

## Dataset

`src/dataset.py` builds the training and evaluation splits from generated decks, one case per base-deck seed, so no deck appears in two splits:

| Split | Seeds | Faults | Target |
|---|---|---|---|
| `train` | from 10,000 | classes 1, 3, 4, 5, 6, 8, plus 20% healthy | 4,000 |
| `val` | from 20,000 | as `train` | 400 |
| `test` | from 30,000 | all 8 classes, plus 20% healthy; classes 2 and 7 appear only here | 120 |
| `hard` | from 40,000 | two faults in one deck, single-keyword unit slips, a contact one layer off the logged one, a water relative-permeability endpoint that contradicts the core analysis, plus 20% healthy | 40 |

These decks carry a detailed brief: it adds the core-analysis endpoints and the logged oil-water contact, the facts that settle the hard tier's faults. About half the seeds write the deck and its brief in FIELD units (feet, psia, lb/ft3, stb/day), the rest in METRIC, so neither unit keyword marks a fault by itself. The hard tier's prompt says a deck may hold more than one fault, and never how many.

Every case is self-checked with OPM Flow before it is kept:
- the ground-truth fix must pass the grader;
- the unfixed deck must fail it;
- in a two-fault deck, each fix alone must fail too.

The first passing cases of each group, in seed order, are kept. Each case also holds `target`, the SFT answer built from the injectors' ground truth.

```bash
~/.venvs/halo/bin/python dataset.py build hard test val train   # about 20 minutes on 24 cores
~/.venvs/halo/bin/python dataset.py verify                      # re-hash case files against the manifests
~/.venvs/halo/bin/python audit.py                               # shortcut audit; grades a lookup baseline with OPM Flow (about 3 minutes)
~/.venvs/halo/bin/python dataset.py freeze test hard            # later builds refuse to change them
```

Case files go to `DECKFIX_DATA` (default `~/deckfix-data`), outside git. `splits/<split>.json` is the committed manifest: each case's id, seed, group, fault, mode and sha256, plus the split's own sha256 and the drop counts. The frozen test and hard case files are also committed in `data/` (5.5 MB); `DECKFIX_DATA=../data ~/.venvs/halo/bin/python dataset.py verify test hard` checks them. Train and val stay outside git.

### SFT files

`sft.py build` writes train and val in Halo's conversation format (`{"id", "prompt": [system, user, assistant]}`) to `DECKFIX_DATA/sft/`, in two variants. The system and user turns are exactly what `eval` sends. The assistant turn is the ground-truth answer:

- `rationale/` (the default for training) puts a short `"rationale"` first in the JSON, before the verdict, class and edits. `src/rationale.py` builds it from checks an engineer would run, and it cites only numbers the prompt prints: units, depths, pressures, contact, permeability range, densities, injection balance, the water relative-permeability endpoint and the run curves. Then it names the class and the fix. A seed-chosen phrasing per check, opener and conclusion gives each class several wordings. `parse_answer` ignores the extra key, so the eval prompt and grading are unchanged.
- `plain/` holds the same answer without the rationale, for an ablation.

```bash
~/.venvs/halo/bin/python test_rationale.py      # every cited number is in the prompt, the fix, or a recomputed ratio of prompt numbers
~/.venvs/halo/bin/python sft.py build           # train and val, both variants; sha256 per file in splits/sft.json
PYTHONPATH=<dir with tokenizers> ~/.venvs/halo/bin/python sft.py stats train val test hard   # rationale length in Lightning tokens
```

## Models

`eval` takes a model name. Names in `ENDPOINTS` (`src/llm.py`) and names starting with `vllm-` go to an OpenAI-compatible chat-completions endpoint. Every other name goes to the Gemini API.

| Name | Endpoint | Key | Notes |
|---|---|---|---|
| `nemotron-3.5-lightning` | OpenRouter `nvidia/nemotron-3.5-lightning` | `OPENROUTER_API_KEY` | Pinned to BF16 providers, thinking on |
| `nemotron-3.5-lightning-nim` | build.nvidia.com `nvidia/nemotron-3.5-lightning-30b-a3b` | `NVIDIA_API_KEY` | Free trial endpoint, serves the NVFP4 checkpoint |
| `nemotron-3.5-lightning-nothink` | OpenRouter, as above | `OPENROUTER_API_KEY` | Thinking off |
| `qwen3.6-35b-a3b` | OpenRouter `qwen/qwen3.6-35b-a3b` | `OPENROUTER_API_KEY` | Open peer; FP8 providers (none serves BF16), thinking with a 16,384 budget, Lightning's sampling |
| `gpt-oss-120b` | OpenRouter `openai/gpt-oss-120b` | `OPENROUTER_API_KEY` | Open peer; BF16 providers, reasoning effort `high`, Lightning's sampling |
| `gpt-6.2-astra` | OpenAI `gpt-6.2-astra` | `OPENAI_API_KEY` | Frontier reference, hard tier only; reasoning effort `medium`, API-default sampling, priced from OpenAI's list |
| `vllm-<served-name>` | vLLM at `VLLM_BASE_URL` (default `http://localhost:8000/v1`) | `VLLM_API_KEY`, optional | Sends `thinking_token_budget` 16,384, which the server enforces |
| `vllm-<served-name>-nothink` | the same server | as above | Thinking off |
| anything else | Gemini API | `GEMINI_API_KEY` | Gemma models go through the same API |

Lightning is sampled in thinking mode at temperature 1.0 and top-p 0.95, as NVIDIA's model card recommends. Each request may produce up to 32,768 tokens. OpenRouter's BF16 providers ignore a reasoning budget, so unbounded thinking can use the whole cap without answering. Every result row records its request settings (`settings`).

`eval --split test,hard` runs the frozen splits instead of the 33 pilot cases, after checking every case file against its manifest. Results go to `results/eval_<splits>_<model>.{json,md}`. Hosted routes ask one case at a time and stop on a daily cap, an HTTP 402 or 3 errors in a row. The first answer a hosted run pays for is its smoke: its cost times the cases still uncached is the estimate, and the run stops there if the estimate is over `DECKFIX_API_MAX_USD` (default $2), or later once its spend reaches it. Each row records its cost (`cost_usd`), from OpenRouter's reported cost or the endpoint's list price. `--concurrency N` is for `vllm-*` routes only: it keeps N requests in flight and grades answers with OPM in a process pool as they arrive. Every answer is cached in `results/raw/` as it arrives, so `resume` asks only what is left.

To serve base Lightning in BF16 yourself, `serve_modal.py` runs it with vLLM on one Modal H100, on Halo's published vLLM image. It runs at most one container, which takes 64 requests at once and exits after 32 minutes. `modal_eval.sh` starts it, runs `pilot.py` against it and stops the app on exit. It meters GPU spend from launch: `pilot.py` sends one smoke request per model, prints an estimate and stops if the estimate is over `DECKFIX_GPU_MAX_USD` (default $2), and the run is killed when the spend reaches it. Run it inside WSL from `deckfix/`, with Modal signed in:

```bash
bash modal_eval.sh eval vllm-lightning-base vllm-lightning-base-nothink --split test,hard --concurrency 64
```

## General-skills check

`src/general.py` scores a served model on fixed public subsets: IFEval (300, graded with lm-eval 0.4.13's instruction checkers), MMLU-Pro (280, 20 a category), GSM8K (250) and BFCL v3 simple and multiple (200, AST check on native tool calls). The subsets and their pinned revisions are in `general/`. It guards the deck training against drift from base Lightning. It is not the organizers' general check.

```bash
PYTHONPATH=<dir with lm-eval[ifeval]==0.4.13 and pyarrow> ~/.venvs/halo/bin/python general.py fetch   # rewrite the subsets
PYTHONPATH=<same> ~/.venvs/halo/bin/python general.py check     # every grader passes the reference answers, fails altered ones
DECKFIX_SCRIPT=general.py DECKFIX_MAX_NUM_SEQS=256 DECKFIX_GPU_MAX_USD=3 DECKFIX_MAX_CONTAINER_MIN=45   bash modal_eval.sh eval vllm-lightning-base@0 vllm-lightning-base-nothink@0 --concurrency 256
```

Both modes of one model take about 30 min of H100 with the load, so the cap and the container's life go up from their defaults.

`src/score_ckpt.py` scores a trained save for the checkpoint choice in one server life: the general check in both modes, then val with thinking off (about 22 min, $1.5):

```bash
DECKFIX_SCRIPT=score_ckpt.py DECKFIX_SERVE_CKPT=lightning-lora-resft/checkpoint-326 DECKFIX_SERVED_NAME=lightning-resft-e2 \
  DECKFIX_MAX_NUM_SEQS=256 DECKFIX_GPU_MAX_USD=2.5 DECKFIX_MAX_CONTAINER_MIN=40 bash modal_eval.sh vllm-lightning-resft-e2
```

## Replay rows

`src/replay.py` builds the general rows the re-SFT trains beside the deck rows: base Lightning's own answers to public prompts (instruction following, chat, GSM8K and MATH train, Hermes function calling), half with thinking on. `fetch` draws the prompts at pinned revisions into `replay/`, `generate` asks base Lightning on OpenRouter (BF16 providers; a smoke batch, an estimate and a stop at `DECKFIX_API_MAX_USD`), and `build` keeps the answers that pass its filters and writes `sft/replay.jsonl` and `sft/rationale/train+replay.jsonl` under `DECKFIX_DATA`, hashed in `splits/sft.json`. The answers cannot be regenerated bit for bit, so the published dataset carries the rows.

## Organizer re-run

`eval/eval.sh --model <hub id or path> --seed <int>` is the submission's eval command. It runs in Halo's vLLM 1.3.0 image as root on one GPU. It installs the pinned OPM Flow (`eval/install_opm.sh`: OPM's PPA, signing key committed, every `libopm-*` package at 2026.10-1~noble, the `opm` wheel by hash). It serves the model with vLLM, unless `VLLM_SERVER_URL` names a running server, asks the 160 frozen test and hard decks in each thinking mode and prints one JSON score line per mode. Each request's sampling seed comes from `--seed` and the deck's id (`pilot.py eval vllm-<name>@<seed>`).

`eval/check_image_modal.py` runs the install in that image on a Modal CPU container and grades a model's cached answers there, to compare with the dev host.

`train.sh` is the reproduce command: it fetches the training rows (deck and replay rows, mixed) from the published dataset, checks them against `splits/sft.json`, and runs Halo's LoRA SFT under torchrun on one 8-GPU node. `--rebuild` regenerates the deck rows with OPM Flow instead (`dataset.py rebuild`, `sft.py rebuild`), checked against the committed manifests, then fetches the replay rows by hash and mixes them (`replay.py mix`).

## Training on Modal

`sft_modal.py` runs Halo's LoRA SFT on one 8xH100 Modal node, on Halo's published Hopper image with this repo's `halo/` and `scripts/` in place of the image's copy. Base weights come from the `deckfix-hf-cache` volume and checkpoints go to the `deckfix-ckpt` volume, never to git. Run inside WSL from `deckfix/`:

```bash
~/.venvs/halo/bin/modal run sft_modal.py::doctor           # one H100: arch, driver R580+, the image's GPU stack
DECKFIX_SFT_DATA=<rows.jsonl> ~/.venvs/halo/bin/modal run sft_modal.py::check_config   # CPU: parse the YAML, import the script
DECKFIX_SFT_DATA=<rows.jsonl> ~/.venvs/halo/bin/modal run sft_modal.py::check_render   # CPU: every row through Halo's chat render
DECKFIX_SFT_DATA=<rows.jsonl> ~/.venvs/halo/bin/modal run sft_modal.py::train          # 8xH100, hard timeout 25 min (DECKFIX_SFT_TIMEOUT_MIN)
```

`DECKFIX_SFT_CONFIG` picks the YAML: `sft/smoke-lora.yaml` (the default, the pipeline smoke) or `sft/full-lora.yaml` (3 epochs on all of train, folded saves at epochs 2 and 3), or the re-SFT on the checklist rows: `sft/resft-lora.yaml` (2 epochs, saves at epochs 1 and 2) and its one-epoch, single-save fallback `sft/resft-lora-1epoch.yaml`. The recipe folds its adapters into each save, so a checkpoint is servable as it is: `DECKFIX_SERVE_CKPT=<dir on the volume> DECKFIX_SERVED_NAME=<name> bash modal_eval.sh eval vllm-<name>-nothink --split val --ids <id,...>` serves it and asks the given cases. Check checkpoints on `val` only: test and hard are for baselines and the chosen checkpoint's final eval.

## Files

| File | What it does |
|---|---|
| `src/deck.py` | Splits a deck into keyword blocks, applies edit operations (the model's answer format), and summarizes large arrays for prompts |
| `src/gen.py` | Seeded generator of small oil-water waterfloods, in METRIC or FIELD units, with a brief for each; also a de-identified SPE1 base (FIELD, 3-phase) |
| `src/faults.py` | Injectors for the 8 fault classes and the hard tier's variants. Each returns the injecting edits and the ground-truth fix |
| `src/dataset.py` | Builds, verifies and freezes the generated splits |
| `src/audit.py` | Shortcut audit of the splits: value diversity, a train-only lookup baseline graded with OPM Flow, overlap and near-duplicate checks, brief facts; writes `splits/audit.json` |
| `src/rationale.py` | Builds each SFT target's rationale from checks on what the prompt shows |
| `src/test_rationale.py` | Checks every rationale's numbers against its prompt, and that the eval prompt is unchanged |
| `src/sft.py` | Writes the SFT files, with and without the rationale, a seeded subset, and their length stats with Lightning's chat template |
| `src/general.py`, `general/` | The general-skills check and its fixed public subsets |
| `src/replay.py`, `replay/` | Replay rows: the prompts, their sources, and base Lightning's filtered answers |
| `sft_modal.py`, `sft/` | LoRA SFT on a Modal 8xH100 node, and its configs |
| `splits/` | Split manifests, the audit report and the SFT file manifest (`sft.json`) |
| `src/sim.py` | Runs `flow`, collects log messages and summary vectors, and builds the shut-in (no wells) variant |
| `src/grade.py` | The six gates: runs, consistency, material balance, equilibrium, reference match, minimality |
| `src/llm.py` | Builds prompts and calls the Gemini API or an OpenAI-compatible endpoint |
| `src/pilot.py` | Command-line entry point (`check`, `sort`, `cases`, `eval`, `resume`, `regrade`) |
| `src/summarize.py` | Compares models across `results/eval_*.json` |
| `results/cases/` | The 33 cases: 20 silent faults, 4 silent faults the sort pass found, 4 crash faults (`array_count` is left out of scoring) and 5 healthy decks |
| `results/sort.md` | Observed outcome of every fault variant on every base deck |
| `results/eval_<model>.md` | Per-model results on the 33 cases; `results/comparison.md` puts the pilot's two models side by side |
| `results/raw/<model>/` | Every successful API answer, saved before grading; `resume` and `eval` reuse them instead of calling the API again. Not committed |

## License and data credit

The code and the generated decks are under the Apache License 2.0 (`LICENSE`).

The SPE1 decks in `decks/opm-tests/` come from [OPM/opm-tests](https://github.com/OPM/opm-tests) (`spe1/`); see `decks/opm-tests/SOURCE.txt` for the commit. They keep their own license, stated in each file's header: the Open Database License 1.0, with contents under the Database Contents License 1.0.
