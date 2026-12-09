---
license: other
license_name: openmdw-1.1
license_link: https://openmdw.ai/license/1-1/
base_model: nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16
datasets:
- <hf-user>/deckfix
tags:
- halo
- white-circle-halo-competition
- reservoir-simulation
- opm-flow
- lora
library_name: transformers
pipeline_tag: text-generation
---

# Nemotron 3.5 Lightning deckfix

Made for the White Circle Halo Competition, track `ft-nemotron`, and trained with [Halo](https://github.com/whitecircle/halo).

Given an OPM Flow (ECLIPSE) reservoir deck that runs without errors, its run log and the engineer's brief, the model decides whether the deck is physically correct for the brief. If it is not, it names the fault and fixes it with minimal keyword-level edits. It answers in JSON: a checklist rationale, a verdict, a fault class, a diagnosis and the edits.

## Training

- Base: `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16`.
- Halo LoRA SFT (`deckfix/sft/resft-lora.yaml`): r 32, alpha 64, on attention, Mamba in/out and expert up/down projections, EP8 on 8xH100, 2 epochs, LR 1e-4, seed 0. The expert adapters are folded in, so this repository holds full weights that vLLM serves like the base model.
- Data: [`<hf-user>/deckfix`](https://huggingface.co/datasets/<hf-user>/deckfix), `sft/rationale/train+replay.jsonl`: 6,000 generated deck rows across 9 fault classes, two-fault decks and healthy decks, and 1,060 replay rows sampled from base Lightning on public instruction, chat, math and tool-calling prompts. No frontier model's output is in the data.
- The checkpoint (epoch 2) was chosen on val only. Two offline GRPO runs from it lost on val and are not this model.

## Results

Decks handled correctly (a faulty deck fixed, graded by OPM Flow, or a healthy deck kept) on 160 frozen test and hard decks, temperature 1.0, top_p 0.95. Thinking off: eval seeds 0, 1 and 2; thinking on: seed 0.

| | Thinking off | Thinking on (16,384-token budget) |
|---|---|---|
| Base Lightning | 2, 3, 6 /160 (mean 0.023) | 26/160 |
| This model | 100, 107, 100 /160 (mean 0.640) | 62/160 |

General check against base, thinking on: IFEval, MMLU-Pro, GSM8K and BFCL average 87.5% against 89.1%; thinking off, 80.0% against 78.1%.

## Use

Serve it with vLLM as the base model is served, with thinking off (`chat_template_kwargs: {"enable_thinking": false}`). `deckfix/eval/eval.sh` in the code repository holds the launch flags, the prompt and the grader.

## Limits

- Fault classes held out of training stay near 0 with thinking off: 1 of 120 decks fixed across three seeds. The model learned the trained faults, not a general check of a deck against its brief.
- With thinking on it flags most healthy decks.
- The decks are SPE1-derived black-oil models with one producer and one injector.
- It is a research model for a competition, not a tool to trust with a real reservoir study unchecked.

## License

The base model's OpenMDW-1.1 license applies to these weights.
