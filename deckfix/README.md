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
```

From Windows Git Bash, run `export WSLENV=GEMINI_API_KEY:OPENROUTER_API_KEY:NVIDIA_API_KEY` first to pass the keys through to WSL. Keys come from environment variables only.

Simulation run directories go to `~/halo-pilot/runs`, which you can override with `RUN_ROOT`. Results go to `deckfix/results/`.

## Models

`eval` takes a model name. Names in `ENDPOINTS` (`src/llm.py`) and names starting with `vllm-` go to an OpenAI-compatible chat-completions endpoint. Every other name goes to the Gemini API.

| Name | Endpoint | Key | Notes |
|---|---|---|---|
| `nemotron-3.5-lightning` | OpenRouter `nvidia/nemotron-3.5-lightning` | `OPENROUTER_API_KEY` | Pinned to BF16 providers, thinking on |
| `nemotron-3.5-lightning-nim` | build.nvidia.com `nvidia/nemotron-3.5-lightning-30b-a3b` | `NVIDIA_API_KEY` | Free trial endpoint, serves the NVFP4 checkpoint |
| `nemotron-3.5-lightning-nothink` | OpenRouter, as above | `OPENROUTER_API_KEY` | Thinking off |
| `vllm-<served-name>` | vLLM at `VLLM_BASE_URL` (default `http://localhost:8000/v1`) | `VLLM_API_KEY`, optional | Sends `thinking_token_budget` 16,384, which the server enforces |
| anything else | Gemini API | `GEMINI_API_KEY` | Gemma models go through the same API |

Lightning is sampled in thinking mode at temperature 1.0 and top-p 0.95, as NVIDIA's model card recommends. Each request may produce up to 32,768 tokens. OpenRouter's BF16 providers ignore a reasoning budget, so unbounded thinking can use the whole cap without answering.

To serve base Lightning in BF16 yourself, `serve_modal.py` runs it with vLLM on one Modal H100, on Halo's published vLLM image. `modal_eval.sh` starts it, runs `pilot.py` against it and stops the app on exit. Run it inside WSL from `deckfix/`, with Modal signed in:

```bash
bash modal_eval.sh eval vllm-lightning-base
```

## Files

| File | What it does |
|---|---|
| `src/deck.py` | Splits a deck into keyword blocks, applies edit operations (the model's answer format), and summarizes large arrays for prompts |
| `src/gen.py` | Seeded generator of small METRIC oil-water waterfloods with a brief for each; also a de-identified SPE1 base (FIELD, 3-phase) |
| `src/faults.py` | Injectors for the 8 fault classes. Each returns the injecting edits and the ground-truth fix |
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
