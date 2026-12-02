# Build notes

Working notes for the `ft-nemotron` entry. `SUBMISSION.md` is the submission's description; this file is not.

## Status, Dec 1

- `competition/submission.yaml`: `track: ft-nemotron`, `extra.model` set, `builds_on` lists the Day-0 pilot, the OPM/opm-tests SPE1 decks and OPM Flow. Acknowledgment recorded.
- `deckfix/` holds the pilot: fault injectors, the OPM Flow grader, the 33 cases and the pilot's Gemini and Gemma results. It runs from its new home with `~/.venvs/halo/bin/python`. `pilot.py check` grades all 33 ground-truth fixes and all 33 pass. Three unfixed faulted decks fail, as they should.
- `deckfix/src/llm.py` talks to any OpenAI-compatible endpoint. The full `eval` path was tested offline against a fake local server.
- One base-Lightning smoke request went through OpenRouter (BF16), on case `c4_unit_swap_101`. It returned HTTP 200 after 73 s and cost $0.0054, as OpenRouter reports it. It used 2,402 prompt tokens and hit the 32,768-token output cap: 26,563 reasoning tokens and an empty answer, so no JSON. The grader scored it not valid; the unfixed deck runs with a reference error of 1.30. So the endpoint works, but with thinking unbounded Lightning does not finish an answer on this case. A full run at this rate costs at most 33 × $0.0054, about $0.18.
- A second request on the same case set OpenRouter's `reasoning.max_tokens` to 16,384. The provider ignored it: all 32,768 output tokens went to reasoning (`finish_reason: length`), the request cost $0.0067 and again returned no answer. The two smoke requests cost $0.012 in total. OpenRouter's request no longer sends that field. The build.nvidia.com entry sends NVIDIA's own `reasoning_budget`, which is untested.
- Thinking off (`nemotron-3.5-lightning-nothink`, OpenRouter BF16), on the same case: it answered in 0.9 s, using 2,402 prompt and 118 output tokens at $0.00016, and the JSON parsed. The answer was wrong: it called the unit-system fault `contact_depth` and replaced `WCONPROD`, so the deck still misses the reference by 1.30. A 33-case run at this rate costs about $0.005.
- vLLM on Modal (`vllm-lightning-base`, BF16, one H100, thinking budget 16,384 enforced by the server), on the same case:
  - The budget held: 16,383 reasoning tokens, then a parsed answer (`finish_reason: stop`, 16,487 output tokens).
  - The request took 61 s at about 283 tokens/s.
  - The answer was wrong: it called the fault `deck_structure` and edited `BOX`, so the deck still misses the reference by 1.30.
  - With the weights cached in the `deckfix-hf-cache` volume, the server was healthy 182 s after launch.
  - The four attempts used about 14 minutes of H100 time, from 18:34 to 18:46 CST. Modal's billing page has the exact cost.
  - Fixes on the way: Modal needs a `python` link and its own packages beside the image's `PYTHONPATH`, and one H100 fits 919 Mamba cache slots, so `--max-num-seqs 64`.
  - `deckfix/modal_eval.sh` serves, runs `pilot.py`, and stops the app on exit.
- At about 60 s a case, run one after another, a 33-case run on Modal takes about 35 minutes of H100 time, about $2–2.5.
- The key is in WSL's `~/.profile`, so the WSL login shell sees it.

## Where to query base Nemotron 3.5 Lightning

Prices are from OpenRouter's public models API on Dec 1. The cost per 33-case run is an estimate: about 0.1M input tokens, and 0.5M output tokens with thinking on (Gemma 4 26B, also a thinking model, used 0.49M in the pilot). The worst case is every answer hitting the 32,768-token cap, about 1.1M output tokens.

| Option | Weights | Price per M tokens, in / out | Per 33-case run |
|---|---|---|---|
| OpenRouter `nvidia/nemotron-3.5-lightning`, BF16 providers only (DeepInfra, CoreWeave) | BF16 | $0.06–0.07 / $0.16–0.20 | about $0.10, at most about $0.22 |
| build.nvidia.com trial (`integrate.api.nvidia.com`) | NVFP4 | free, rate-limited, trial terms | $0 |
| OpenRouter `:free` (served by NVIDIA) | NVFP4 | free, rate-limited | $0 |
| vLLM on Modal, one H100 | BF16 | GPU time, plus a 60 GB download per cold start | about $1–2 |

Recommendation: use OpenRouter pinned to BF16 (`pilot.py eval nemotron-3.5-lightning`) for the baseline. The trained model is the BF16 checkpoint, so the baseline should be BF16 too, and it costs cents. The free NVIDIA endpoint (`nemotron-3.5-lightning-nim`) serves NVFP4, so it suits smoke tests but not the reported baseline. Keep Modal for serving the trained model (`vllm-<served-name>`).

To unblock, the participant creates a key on OpenRouter (the small OpenRouter credits cover it) and exports it. From Git Bash, pass it to WSL. One smoke request:

```bash
export OPENROUTER_API_KEY=...   # never commit it
export WSLENV=OPENROUTER_API_KEY
wsl -e bash -lc 'cd ".../halo-private/deckfix/src" && ~/.venvs/halo/bin/python -c "
import pilot; r = pilot.eval_case(\"nemotron-3.5-lightning\", pilot.load_cases()[\"c4_unit_swap_101\"])
print(r[\"api_error\"], r[\"valid\"], r[\"answer\"][\"diagnosis\"], r[\"usage\"])"'
```

The answer is cached in `results/raw/`, so the full `eval` reuses it instead of paying for it again.

## Next step, Day 2

Both bounded options now answer on the smoke case: thinking off on OpenRouter, and a 16k budget on Modal. One wrong answer on one case says nothing about accuracy, so the choice is about cost and what the baseline means. The options as first laid out:

- Thinking off on OpenRouter (BF16): cheapest, and an honest no-thinking baseline.
- `reasoning_budget` on build.nvidia.com: free, but it serves NVFP4 and needs an `NVIDIA_API_KEY`.
- vLLM on Modal (BF16), where the server enforces the budget: about $1–2 a run, and the same path serves the trained model.
- A higher output cap on CoreWeave (about 236k): still unbounded.

Settle it on one or two requests before the full run. The truncated answer is cached in `results/raw/nemotron-3.5-lightning/`, so delete that folder whenever the request settings change.

Then score base Lightning on all 33 cases as the baseline: `pilot.py eval nemotron-3.5-lightning`, then `summarize.py gemini-3.8-flash gemma-4-26b-a4b-it nemotron-3.5-lightning`. Commit `results/eval_nemotron-3.5-lightning.{json,md}`.
