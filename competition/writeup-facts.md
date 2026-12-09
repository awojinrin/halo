# Write-up fact sheet

Facts for the participant's write-up, one block per section the organizers ask for. The prose is the participant's. Every number traces to `competition/NOTES.md` or `deckfix/results/`.

## What and why

- Task: audit an OPM Flow (ECLIPSE) deck that runs without errors against the engineer's brief; if it is wrong, name the fault and fix it with minimal keyword edits. Silent faults (a unit slip, a contact entered as an elevation, a density swap) run cleanly and give wrong answers.
- Base Nemotron 3.5 Lightning cannot do it: 2/160 test and hard decks with thinking off, 26/160 with 16k tokens of thinking, and it flags 28 of 32 healthy decks with thinking on.

## Method

- Generator (`deckfix/src`): SPE1-derived base decks, one of 9 fault classes injected (or two, or none), each case checked with OPM Flow 2026.10: the faulty deck runs and fails the grader, and the reference fix passes it.
- Splits by seed range, frozen before training: train 6,000, val 514 (with 54 decks of a class held out of train as a transfer probe), test 120 and hard 40 (with classes held out of train). Nearest-neighbour overlap from eval to train: Jaccard at most 0.14.
- Targets with a checklist rationale before the verdict and edits, written by code from the injected fault.
- Replay rows: 1,060 answers of base Lightning on public prompts (instruction following, chat, math, tool calls), sampled on OpenRouter and filtered, to hold general skills.
- Halo LoRA SFT on 8xH100, EP8: r 32, alpha 64, attention, Mamba in/out and expert up/down, 2 epochs, LR 1e-4; expert adapters folded on save.
- Checkpoint chosen on val only: the probe class first, then decks handled; general-skill floor (IFEval, MMLU-Pro, GSM8K, BFCL) within 3 points of base on the mean with thinking on.
- Negative results: two offline GRPO runs from the chosen checkpoint (Halo's offline GRPO, OPM-graded rewards on 8 samples a train prompt) lost on val, 264 and 399 against 435. Diagnosis: the groups pushed down "healthy" verdicts 4.5 times harder than false alarms, and quantile-normalized advantages on 0/1 rewards are not zero-sum.

## Results (temperature 1.0, top_p 0.95)

| Decks handled correctly, of 160 | Thinking off | Thinking on |
|---|---|---|
| Base Lightning, seeds 0, 1, 2 (thinking on: seed 0) | 2, 3, 6 (mean 3.7) | 26 |
| Fine-tuned (re-SFT epoch 2), seeds 0, 1, 2 (thinking on: seed 0) | 100, 107, 100 (mean 102.3) | 62 |
| Earlier SFT checkpoint (Dec 2), seed 0 | 108 | not run |
| Qwen3.6-35B-A3B, GPT-OSS-120B (thinking) | | 41, 46 |
| Gemini 3.8 Flash | | 158 |

- Trained classes on test: 8 to 12 of 12 each. Held-out classes: 1 of 120 decks fixed with thinking off, across three seeds. Headline means: 0.0229 and 0.6396; test 0.0306 and 0.7194, hard 0.0 and 0.4.
- General check, mean of four suites: thinking on 87.5% (base 89.1%), thinking off 80.0% (base 78.1%).
- About 700 output tokens a deck with thinking off, against about 17,000 for base with thinking.

## How to reproduce

- Train: `bash deckfix/train.sh` (8xH100, about 25 min; `--rebuild` regenerates the deck rows with OPM and checks them against the manifests).
- Eval: `bash deckfix/eval/eval.sh --model <hub id or path> --seed <n>` (one GPU, under an hour for both modes).

## Third-party materials

- `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16` (OpenMDW-1.1).
- OPM/opm-tests SPE1 decks, commit 3856fb8deab9 (ODbL 1.0, DbCL 1.0); OPM Flow 2026.10.
- Replay prompts: `allenai/tulu-3-sft-personas-instruction-following`, `HuggingFaceH4/ultrachat_200k`, `openai/gsm8k`, `EleutherAI/hendrycks_math`, `NousResearch/hermes-function-calling-v1`.
- General check suites and baselines as listed in `deckfix/README.md`.
- Team lead: @awojinrin

## Platforms used

- **Modal:** all training, serving and scoring. One H100 for vLLM serving (pilot, baselines, val scoring, general checks, GRPO sampling, final eval), 8xH100 for every SFT and GRPO run. About $21.6 from the Starter plan's credit and about $47.5 from the $208.42 competition credit. Also the HF uploads from the checkpoint volume and the end-to-end run of `eval.sh` on the published model. Code: `deckfix/sft_modal.py`, `deckfix/serve_modal.py`, `deckfix/modal_eval.sh`, `deckfix/hub_modal.py`, `deckfix/eval_modal.py`.
- **OpenRouter:** the hosted baselines (Gemini 3.8 Flash, Qwen3.6-35B-A3B, GPT-OSS-120B) and the replay rows from base Lightning: about $5.07. Code: `deckfix/src/llm.py`, `deckfix/src/replay.py`.
- **OpenAI:** gpt-6.2-astra on hard as a reference, $0.879. Its outputs are not training data.
