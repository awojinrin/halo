# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-nemotron
- Model: nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16
- Category (optimization tracks): <!-- data-processing | tokenization | sft-step-time | async-rl | weight-sync | other -->
- Reference row (optimization tracks): <!-- the row ID, the same value as extra.reference_row in submission.yaml -->
- Best-use tracks: <!-- modal, baseten, nebius, openrouter, firecrawl, lovable, white-circle, or none -->
- Team lead: @awojinrin
- Branch of the public fork that holds the final code: <!-- for example work -->

## What changed and why

Base Nemotron 3.5 Lightning cannot audit an OPM Flow (ECLIPSE) reservoir deck: given a deck that runs without errors and the engineer's brief, it flags nearly every healthy deck and fixes almost no faulty one. We post-trained it with Halo's LoRA SFT (`deckfix/sft/resft-lora.yaml`, EP8 on 8xH100) to decide whether the deck matches the brief and, if not, to fix the silent fault with minimal keyword edits. The training decks come from `deckfix/src`, which injects one of 9 fault classes, or two at once, into SPE1-derived decks and checks each reference fix with OPM Flow; every target carries a checklist rationale before its verdict and edits. Replay rows sampled from base Lightning keep its general skills. The new code is all under `deckfix/`; Halo itself is unchanged.

## Result

Decks handled correctly (a faulty deck fixed, as graded by OPM Flow, or a healthy deck kept) on the 160 frozen test and hard decks, thinking off: **0.0229 for base Lightning, 0.6396 fine-tuned**, the mean of eval seeds 0, 1 and 2 (base 2, 3 and 6 of 160; fine-tuned 100, 107 and 100). vLLM 0.32.0 on one H100, BF16, temperature 1.0, top_p 0.95, 32,768-token output cap, 3 repeats.

- Test, 120 decks, thinking off: 0.0306 → 0.7194
- Hard, 40 decks, thinking off: 0.0 → 0.4
- Test and hard, 160 decks, thinking on (16,384-token budget), seed 0 only: 0.1625 → 0.3875

## How to reproduce

```bash
bash deckfix/train.sh
```

8 GPUs, measured on H100, about 25 minutes. It trains `deckfix/sft/resft-lora.yaml` on the published training rows, checked by sha256.

The eval, `bash deckfix/eval/eval.sh --model <hub id or path> --seed <n>`, trains nothing. It runs as root on one GPU in `public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0`, with no extra capabilities. Its setup is part of grading: it installs the grader, OPM Flow 2026.10 (`deckfix/eval/install_opm.sh`), and serves the model with vLLM unless `VLLM_SERVER_URL` names a running server. It needs network access to Launchpad's OPM PPA and the Ubuntu archive, to PyPI for the `opm` package (pinned by hash) and to HuggingFace for the model. Run that way from a clean checkout on the published model, it took 29.5 minutes for both modes, setup included.

## What it builds on

- The Day-0 pilot by @awojinrin (pre-competition), ported into `deckfix/`: fault injectors, the OPM Flow grader and the 33-case eval.
- SPE1 decks from [OPM/opm-tests](https://github.com/OPM/opm-tests), commit 3856fb8deab9.
- [OPM Flow](https://opm-project.org) 2026.10 and the `opm` Python package.

## Limits

- Fault classes held out of training stay near 0 with thinking off: 1 of 120 decks fixed across three seeds (test c2 and c7, hard unit slip and water endpoint), and the val probe class at 11 of 54: the model learned the trained faults, not a general check of a deck against its brief.
- With thinking on it handles 0.3875 and flags most healthy decks.
- The SFT checkpoint it replaced handled 108 of 160 at seed 0, against 100 for this model at seed 0 and 102.3 over three seeds; it was not trained on the newer classes, which val weighs and test does not hold. The checkpoint was chosen on val only.
- Two offline GRPO runs from it lost on val and are not submitted.
- Decks are SPE1-derived black-oil models with one producer and one injector.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @awojinrin, 2026-12-01
