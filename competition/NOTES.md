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

## Baseline, Dec 1

Base Lightning was scored on all 33 cases in both bounded modes. The table is in `deckfix/results/baseline_lightning.md`, and the per-case results are in `deckfix/results/eval_<model>.{json,md}`.

| | Thinking off (OpenRouter, BF16) | 16k thinking budget (vLLM on Modal, BF16) |
|---|---|---|
| Silent faults fixed | 0/20 | 2/20 (both `permeability_scale`) |
| Silent fault class right | 0/20 | 3/20 |
| Pilot-found silent faults fixed | 0/4 | 0/4 |
| Crash faults fixed | 0/3 | 2/3 |
| Healthy decks: false alarms | 5/5 | 4/5 |
| Unparseable answers | 2 | 1 |
| Output tokens | 40k | 529k |
| Cost | about $0.005 | 31 H100-minutes (18:48�19:19 CST) |

Base Lightning calls almost every deck faulty, and most of its edits go to the wells (`WELSPECS`, `COMPDAT`, `WCONINJE`) whatever the fault. In thinking mode every answer finished inside the budget. These numbers come from one sample per case at temperature 1.0, so small differences between the two modes are within noise.

## Gemini 3.8 Flash re-runs, Dec 1

The pilot left 4 Gemini cases unanswered. A `resume` on Dec 1 answered `c5_perm_x1000_107` (valid), so Gemini now stands at 17/17 silent faults fixed, 4/4 pilot-found, 3/3 crash and 0/5 false alarms on 30 of 33 cases. The other three, `c6_density_swap_109`, `c6_density_swap_111` and `c8_owc_wrong_unit_118`, returned HTTP 503 ("high demand") on every attempt: 4 on Nov 29 and 4 on Dec 1, the last two 20 minutes apart. Each 503 came back within seconds, and every other case that got a 503 succeeded on its retry, so these three prompts look rejected rather than unlucky. Dec 1 used 14 of the free tier's 20 daily requests for `gemini-3.8-flash`, if failed attempts count. Re-asking the three through OpenRouter (`GEMINI_VIA_OPENROUTER=1`, Vertex first) was refused before any charge with HTTP 402: OpenRouter reserves the 32,768-token cap at Gemini's $4.125/M output price, and the account could cover only 9,405 tokens. The key's $5 limit is not the cause: OpenRouter's `/api/v1/credits` shows `total_credits: 0` and the account is on the free tier, so the $0.024 spent so far ran on a small free allowance. Adding credits to the account (or redeeming the competition's OpenRouter credits) is the participant's step. Three answers should cost about $0.05.

## Next step

Build the SFT data. The training set must not overlap these 33 eval cases: generate it with new seeds and base decks, and check for near duplicates. Choose the thinking mode the trained model is evaluated in, and evaluate the base the same way. The 16k-budget Modal run is the comparable baseline for a thinking model, and thinking off for a non-thinking one.
