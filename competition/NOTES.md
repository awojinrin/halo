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

## Spend rules (all week)

- GPU credits are for SFT, GRPO and serving our own model, not for baselines: hosted APIs cost cents. NVIDIA's $100 opens Dec 3.
- Modal, as its billing page read on Dec 2 (workspace awojinrin, Starter plan, cycle Dec 1-31): $9.90 used this cycle, paid from the plan's included $30 a month with $0 charged, so $20.10 left. The $200 Halo competition credit is not on the account yet; it waits on the participant's claim. The participant set a $20 usage limit, which leaves about $10 before Modal stops apps. No Modal launch (full SFT, serving, GRPO sampling) until the participant confirms the credit is applied: a run cut off by the limit wastes the minutes it already used. Exception, Dec 2: the participant approved the full LoRA SFT and its val scoring ("Yes, start full SFT", then "Yes, launch it") and raised the usage limit, paid from the Starter credit under a $15 cap for the whole job. The hold is lifted for that run only; GRPO waits for the $200 credit.
- No answer is paid for twice. Every model runs once on the frozen test set and once on the hard tier. Base Lightning on the 33 pilot cases is the only exception.
- Before any batch:
  - send 1 smoke request per new model or route;
  - print a cost estimate from the per-token price and the token estimate;
  - stop and report if the estimate is over $2.
- Keep the answer cache (`results/raw/`). Stop at once on a 402, a daily cap, or 3 errors in a row. Never retry blindly.
- Develop and debug against the free NVIDIA endpoint (NVFP4) or the fake server. Spend OpenRouter credit only on numbers we report.
- Hosted baselines go through paid endpoints when the cost is small, as time matters more than a dollar (decided Dec 2, replacing "Gemini free tier first, OpenRouter on Dec 6"). Gemini Flash runs through OpenRouter (`GEMINI_VIA_OPENROUTER=1`, same model, JSON mode and prompt), reusing any cached free-tier answer. Each row records its route.
- Flash is evaluated once, on test and hard (OpenRouter key limit raised to $12 for it, Dec 2). The Dec 7 fresh batch uses the OpenAI frontier model, not Flash. What is left on the OpenRouter key after these runs is a buffer for re-runs: if a prompt or harness change touches test, re-grade the cached answers and re-ask the hard tier only. Peer re-runs or extra samples go to the Nebius or Baseten credits, not OpenRouter.
- Checkpoints are checked on `val` only (decided Dec 2). Every check of an SFT or GRPO checkpoint, and every training decision, reads `val` answers. The frozen test set and hard tier are asked only for baselines and for the final evals of the chosen checkpoint, so no training choice is tuned on them.
- Frontier outputs are never training data. Training targets are the injectors' ground-truth fixes, and no training deck goes to a paid API.
- Update the ledger after every paid batch.

## Spend ledger

| Date | Platform | What | Cost |
|---|---|---|---|
| Dec 1 | OpenRouter | Lightning, thinking on, 2 smoke requests (both hit the 32,768 cap) | $0.0121 |
| Dec 1 | OpenRouter | Lightning, thinking off, 33 pilot cases (smoke included) | $0.0115 |
| Dec 1 | Modal | Lightning on vLLM, 4 start attempts and the 33-case run with a 16k budget, one H100 | $3.12 metered, paid from Modal's included plan credit ($0.00 billed) |
| Dec 1 | Gemini API, free tier | Flash re-runs: 14 requests, 1 case answered | $0 |
| Dec 1 | OpenRouter | Flash, 3 cases the free tier refused | $0.0335 |
| Dec 1 | Local (WSL, OPM Flow) | Day 2 dataset builds, self-checks and the shortcut audit | $0 |
| Dec 2 | Modal | Lightning on vLLM, test + hard, both modes, 64 in flight, first run: 20.3 H100-minutes (06:16:06 to 06:36:25 CST), stopped at 117/160 thinking answers by the 303 bug | about $1.40 at Dec 1's $0.069/min, paid from Modal's included plan credit |
| Dec 2 | Modal | The same, resumed (approved): 12.5 H100-minutes (06:57:58 to 07:10:27 CST), the 40 thinking and 159 no-think answers left | about $0.86, paid from Modal's included plan credit |
| Dec 2 | Local (WSL) | Rationale build and test, SFT files | $0 |
| Dec 2 | Modal | SFT smoke: 1-H100 doctor (driver and imports; most of the 7 min was the CPU image build), a CPU config check, and a first 8xH100 launch that failed at import in under a minute | about $0.65, paid from Modal's included plan credit |
| Dec 2 | Modal | SFT smoke on 8xH100: 14 LoRA steps, folded save; launch 09:44:23, exit 09:51:54 CST (about 6 min of container) | about $3.5-4.2 at about $0.56/min, paid from Modal's included plan credit |
| Dec 2 | Modal | Serving the smoke checkpoint on one H100 for 3 cases: 4 min (09:52:12 to 09:56:24 CST) | about $0.28, paid from Modal's included plan credit |
| Dec 2 | Modal | Billing page check: cycle usage $9.90, matching the rows above; paid from the Starter plan's included $30, $0 charged; $20.10 left; $20 usage limit; competition credit not yet applied | - |
| Dec 2 | OpenRouter | Gemini 3.8 Flash, test + hard, 160 cases, thinking unbounded, JSON mode; every answer through OpenRouter (the free tier answered none: 503 on all 6 attempts) | $2.949: test $0.0182 a case ($2.178), hard $0.0193 a case ($0.771); the dearest case $0.082 |
| Dec 2 | OpenRouter | Qwen3.6-35B-A3B, test + hard, 160 cases, FP8 providers (CoreWeave 155, PrimeIntellect 4, AkashML 1), thinking budget 16,384 | $1.238: test $0.0070 a case ($0.836), hard $0.0100 a case ($0.402) |
| Dec 2 | OpenRouter | GPT-OSS-120B, test + hard, 160 cases, BF16 providers (Crusoe 143, DeepInfra 17), reasoning effort high | $0.410: test $0.0024 a case ($0.282), hard $0.0032 a case ($0.128) |
| Dec 2 | OpenAI | gpt-6.2-astra, hard only, 40 cases, Chat Completions, reasoning effort medium; 85,775 tokens in (none cached), 4,826 out | $0.879, $0.022 a case, from list prices ($8 in, $40 out per 1M); the OpenAI usage page not checked |
| | | OpenRouter total (key usage, read from the key on Dec 2) | $4.654 of the $12 key limit |
| Dec 2 | Modal | Full SFT CPU config check (CPU container, about 2 min) | a few cents, from the Starter credit |
| Dec 2 | Modal | Full LoRA SFT on 8xH100, 3 epochs, 279 steps, two folded saves: app 14:41:54 to 15:00:26 CST (18.5 min; training 12 min 57 s, each save about 1.7 min) | about $10.4 at $0.56/min, from the Starter credit |
| Dec 2 | Modal | Val scoring on one H100, thinking off, 398 cases each: epoch 2 15:00:37 to 15:05:30 CST (4.9 min), epoch 3 15:05:47 to 15:10:35 CST (4.8 min) | about $0.67 at $0.069/min, from the Starter credit |
| Dec 2 | Modal | Full SFT job total (training, saves, val scoring) | about $11.1 of the $15 cap; about $9 of Starter credit left by these rows, billing page not re-checked |
| Dec 2 | Modal | Final eval of SFT epoch 2 on test + hard, one H100, thinking off, 160 cases (approved: "Yes, run it"): 16:03:43 to 16:07:59 CST (4.3 min) | about $0.29 at $0.069/min; about $8.7 of Starter credit left by the ledger |
| Dec 2 | Local (WSL, OPM Flow) | Re-SFT data: new-class self-checks, val and train rebuilt (8,221 seeds), rationale tests, SFT files, token lengths, shortcut audit | $0 |
| Dec 3 | Local (WSL) | General-check subsets (public HF downloads), grader checks, offline runs against a fake server, image metadata, a from-scratch rebuild of train and val | $0 |
| Dec 4 | Modal | Billing page (read by the parent session): credits $208.42, cycle usage $21.58 of the Starter plan's $30, $0 charged; usage limit raised to $230 after the participant's "Yes to both" | - |
| Dec 4 | Modal | CPU containers from the vLLM and Hopper 1.3.0 images: OPM install test (a failed first try, an apt probe, the passing check), two render checks of the training rows, a config check | about $0.10 |
| Dec 4 | Modal | General check of base Lightning, one H100, both modes: 01:00:58 to 01:26:05 CST (25.1 min, stopped at its $1.80 cap with 1,029/1,030 thinking answers), resumed 01:26:34 to 01:38:17 (11.7 min) | about $2.54 at $0.069/min |
| Dec 4 | Modal | SFT epoch 2 on one H100: general check in both modes, a 16-deck same-seed repeat, the new val (514 decks) thinking off; 37 min to 02:16:28 CST | about $2.55 |
| Dec 4 | OpenRouter | Replay generation: base Lightning on 1,380 public prompts, half thinking on, BF16 providers (DeepInfra, CoreWeave), 32 in flight; smoke 10 + 8 answers, then 1,362 (approved by the participant in this session) | $0.414 |
| Dec 4 | Modal | Re-SFT on 8xH100 (`resft-lora.yaml`, 7,060 rows, 2 epochs, 326 steps, saves at 163 and 326): app 02:18:07 to 02:38:32 CST (20.4 min; training 1,047 s, each save about 2.4 min) | about $11.4 at $0.56/min |
| Dec 4 | Modal | Re-SFT epoch 1 scoring on one H100: general check both modes, then val; app about 02:39 to 03:03:32 CST, stopped by a dropped connection with 1,029/1,030 thinking-off answers | about $1.66 |
| Dec 4 | Modal | Epoch 1 resume: the last general answer and val, 8 min to 03:12:28 CST (val then regraded locally from the cached answers) | about $0.55 |
| Dec 4 | Modal | Re-SFT epoch 2 scoring on one H100: general check both modes, then val; 03:12:29 to 03:35:04 CST (22.6 min) | about $1.56 |
| Dec 5 | Modal | Thinking-on check, one H100 each, 62 val decks (54 probe, 8 healthy): re-SFT epoch 2 to 10:33:07 CST (about 10.3 min), base Lightning 10:33:27 to 10:46:38 CST (13.2 min) | about $1.62 |
| Dec 5 | Modal | Probe rescore, re-SFT epoch 2 thinking off on the 54 rebuilt probe decks, one H100: a start stopped after 0.5 min (a bad id), then 11:13:42 to 11:20:20 CST, with one reload when a file under `deckfix/` changed mid-serve | about $0.50 |
| Dec 7 | Modal | GRPO sampling: re-SFT epoch 2 thinking off, 8 seeds on 960 train prompts (7,680 answers, 5.6M output tokens at 3,822 tokens/s, 256 in flight), one H100, 28 min to 11:34:49 CST; graded locally with OPM. Two CPU config checks (one caught `warmup_ratio`) | about $1.95 |
| Dec 7 | Modal | GRPO training: offline GRPO on 484 groups (3,872 answers), LoRA on re-SFT epoch 2, 8xH100, app 11:37:55-11:47:51 CST (60 steps in 4.6 min, then the gathered save) | about $5.6 |
| Dec 7 | Modal | GRPO checkpoint scored on one H100: the general check in both modes and val thinking off, 28 min to 12:16:42 CST | about $1.93 |
| Dec 7 | Modal | GRPO retry sampling: re-SFT epoch 2 thinking off, 8 seeds on 640 more healthy train decks (5,120 answers, 3.4M output tokens), one H100, 24 min to 13:54:50 CST; graded locally with OPM. One CPU config check | about $1.70 |
| Dec 7 | Modal | GRPO retry training: 608 verdict-balanced groups, z_norm, KL 0.05, LR 1e-5, 8xH100, app 13:58:46-14:11:02 CST (75 steps in 9.3 min, then the gathered save) | about $6.9 |
| Dec 7 | Modal | GRPO retry checkpoint scored on one H100: the general check in both modes and val thinking off, 27 min to 14:38:56 CST | about $1.91 |
| Dec 7 | Modal | Final eval of re-SFT epoch 2 on test + hard, one H100, both modes, seed 0, 160 cases each (approved: "Run the final eval"): 14:52:58 to 15:17:53 CST | about $1.72 |
| Dec 8 | Modal | Eval seeds 1 and 2 of re-SFT epoch 2 and base Lightning on test + hard, thinking off, one H100 each (approved: "Yes, go ahead"): epoch 2 20:10:27 to 20:15:53 CST, base 20:15:54 to 20:26:58 CST (16.5 min) | about $1.14 at $0.069/min |
| Dec 8 | Modal | HF uploads (dataset, model, prune) from CPU containers, 20:51 to 21:05 CST | cents |
| Dec 8 | Modal | `eval.sh` end to end on the hub id, both modes, one H100, from a clean checkout: 21:25:11 to 21:55:51 CST (about 30 min) | about $2.1 |
| | | Modal spend from the $208.42, running total so far | about $47.5 |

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
| Cost | about $0.005 | 31 H100-minutes (18:48 to 19:19 CST) |

Base Lightning calls almost every deck faulty, and most of its edits go to the wells (`WELSPECS`, `COMPDAT`, `WCONINJE`) whatever the fault. In thinking mode every answer finished inside the budget. These numbers come from one sample per case at temperature 1.0, so small differences between the two modes are within noise.

## Gemini 3.8 Flash re-runs, Dec 1

The pilot left 4 Gemini cases unanswered. A free-tier `resume` answered `c5_perm_x1000_107`. The other three, `c6_density_swap_109`, `c6_density_swap_111` and `c8_owc_wrong_unit_118`, got HTTP 503 from the free tier on all 8 attempts each, every 503 returning within seconds. They were answered through OpenRouter's paid Google endpoint (`GEMINI_VIA_OPENROUTER=1`, same model, JSON mode) for $0.034 in total, all three valid. Gemini 3.8 Flash now stands at 20/20 silent faults fixed, 4/4 pilot-found, 3/3 crash and 0/5 false alarms, on all 33 cases.

OpenRouter credits come from a $15 promo grant for the competition. `/api/v1/credits` reports only purchased credits, so it shows `total_credits: 0` with the grant active.

## Dataset and shortcut audit, Dec 1

Task 1 of the Day 2 orders (base Lightning on the 33 pilot cases through OpenRouter BF16) was already done on Dec 1, so it was not run again: a second run would pay twice for the same answers. Every OpenAI-compatible answer now records its serving provider, so later runs show it.

`deckfix/src/dataset.py` builds four splits from generated decks, one case per base-deck seed. Every kept case passed the OPM Flow self-check: the ground-truth fix passes the grader, the unfixed deck fails it, and in a two-fault deck each fix alone fails.

| Split | Seeds | Cases | Healthy | Audit / repair mode | Dropped by the self-check |
|---|---|---|---|---|---|
| train | 10000–15020 | 3,998 | 800 | 3,221 / 777 | 274 |
| val | 20000–20508 | 398 | 80 | 320 / 78 | 28 |
| test | 30000–30162 | 120 | 24 | 97 / 23 | 5 |
| hard | 40000–40054 | 40 | 8 | 40 / 0 | 3 |

- Every drop in train, val and test is a convergence case whose unfixed deck passes the grader, nearly always the negative-rock-compressibility variant, which barely changes the run. Class 3 gets 1.6 seeds per kept case, so no group falls short.
- The hard tier's 3 drops are contacts that would move out of the reservoir.
- Classes 2 and 7 appear only in test.
- The hard tier has 8 two-fault decks, 8 single-keyword unit slips, 8 contacts one layer off the logged one, 8 water relative-permeability endpoints that contradict the core analysis, and 8 healthy decks.

Test and hard are frozen. Their manifests in `deckfix/splits/` hold each case's seed and sha256, with split hashes `f61c3306…` (test) and `472fcbe2…` (hard). A later `build` of either is refused. Rebuilding both from the code in memory reproduced all 160 case hashes. The case files are committed in `deckfix/data/` (5.5 MB, largest file 94 KB). Train (146 MB) and val stay outside git.

### Shortcut audit (`deckfix/src/audit.py`, results in `deckfix/splits/audit.json`)

- **Lookup baseline.** For each class, apply the most common full train fix with its values, given the true class: an upper bound for any class guesser. Graded with OPM Flow.
  - First build: on val, `unit_system` scored 53/53. Every generated deck was METRIC, so the fix was always the same rename (`FIELD` back to `METRIC`), and a model could learn "the FIELD keyword is the fault" without reading the brief.
  - Fix: `gen.generate` takes `units`, and the dataset draws FIELD or METRIC per seed, about half each. A FIELD deck is the same reservoir in feet, psia, lb/ft3 and stb/day, and its brief is in the same units. A healthy FIELD deck is common now, and a unit swap can go either way. The hard tier's unit slips go the other way in a FIELD deck (bar typed into a FIELD deck, and so on). Their variant names lost the unit (`equil_pressure_unit`, `density_unit`, `tops_unit`, `inj_rate_unit`).
  - METRIC output is byte-identical to before, so the pilot's 33 cases are unchanged and `pilot.py check` still passes 33/33.
  - After the rebuild, on val (398 cases): 78/318 faulty cases are valid, and every healthy deck is valid by construction (no edits).
    - `unit_system` 25/53 (a coin flip between the two keywords);
    - `permeability_scale` 26/53 (scale by 1000 or by 1/1000, which the brief's permeability range settles);
    - `deck_structure` 20/53 (the misspelt-keyword fix, which is syntax);
    - `fluid_density` 4/53;
    - `convergence` 3/53;
    - `contact_depth` 0/53.
  - On hard: 0/32 faulty cases valid.
- **Value diversity.** No `replace` fix repeats its values: the most common body covers at most a few percent of a class. The constant fixes are a keyword rename (unit, typo), the SWOF move to PROPS, and scales by an inverse factor, where the one right answer is syntax, units or a factor of 1000.
- **Overlap.**
  - Every case in every split has its own base deck and its own parameter set.
  - Between splits, the overlap is 0 in base decks, parameter sets and normalized deck texts.
  - Each eval deck's nearest train deck by 5-word-shingle Jaccard has median 0.08 and max 0.13. Train decks' own nearest train neighbours have median 0.08 and max 0.14. So no eval deck sits closer to train than train decks sit to each other.
- **Brief facts.** Each silent variant's deciding fact is in the brief and varies from case to case. These include the oil API gravity (487 distinct across 601 density swaps), the logged contact (325 of 325 wrong-unit contacts), the core-analysis water endpoint (8 of 8), and depths and pressures in the deck's units. Viscosity faults are settled by units (1000 times below any oil or brine).
- **Still open.** All generated decks share one template family. The 33 pilot cases, 3 of them on SPE1 (three-phase, FIELD), are the out-of-generator check.

## Base Lightning on test and hard, Dec 2

Base Lightning (BF16) was served with vLLM on one Modal H100 and asked all 160 test and hard cases in both modes, 64 requests in flight. Both modes used temperature 1.0, top_p 0.95 and a 32,768-token output cap. Thinking mode added a 16,384-token thinking budget, which the server enforces. Every result row records its settings. Results are in `deckfix/results/eval_test+hard_vllm-lightning-base{,-nothink}.{json,md}`.

| | Thinking, 16k budget | Thinking off |
|---|---|---|
| Test: faulty decks fixed | 21/96 | 2/96 |
| Test: healthy decks, false alarms | 21/24 | 24/24 |
| Test: class right (faulty) | 26/96 | 27/96 |
| Hard: faulty decks fixed | 1/32 | 0/32 |
| Hard: healthy decks, false alarms | 7/8 | 8/8 |
| Hard: class right (faulty) | 4/32 | 0/32 |
| Unparseable answers (test + hard) | 19 | 10 |
| Answers cut by the 32,768-token cap | 3 | 4 |
| Output tokens | 2.65M | 0.18M |

- In thinking mode most fixes come from three groups: `grid_and_wells` 9/12 (a test-only class), `permeability_scale` 7/12 and `deck_structure` 3/12. `unit_system`, `fluid_density` and `viscosity_scale` are 0/12.
- On hard, thinking mode fixed 1 of 8 water-endpoint decks and nothing else. Neither mode fixed a two-fault deck, a unit slip or a contact one layer off.
- Thinking off names the right class more often in some groups (`contact_depth` 10/12, `convergence` 8/12), but its edits almost never fix the deck.
- One sample per case at temperature 1.0: differences of a few cases between groups are within noise.

Cost and time:
- The two runs took 32.8 H100-minutes, about $2.26 at Dec 1's $0.069/min. That is above the ~$2.10 approved, because the resume's startup took 159 s and the 40 thinking answers ran at a small batch. Modal's billing page has the exact figure.
- Measured decode was 1,350 tokens/s with 64 sequences and 1,710 tokens/s with fewer, against the 2,000 assumed.
- The first run lost no answers: every request that returned was cached, and the resume asked only the rest.

Harness fixes found by this run:
- Modal's proxy answers a request older than 150 s with a 303 to a result URL. The client now follows it for as long as the request runs; urllib's default failed every request over 750 s.
- A model's `replace` body given as a list crashed grading. A malformed edit field is now skipped and logged, like other malformed edits.

## Gemini 3.8 Flash on test and hard, Dec 2

Flash ran all 160 frozen cases through OpenRouter's Google endpoints, with the pilot's settings: the same prompt, JSON mode, thinking unbounded under the 32,768-token cap, the API's default sampling. Every row records its route. Results: `deckfix/results/eval_test+hard_gemini-3.8-flash.{json,md}`; the per-split table is `deckfix/results/comparison_test+hard.md`.

| | Base Lightning, thinking 16k | Base Lightning, thinking off | Gemini 3.8 Flash |
|---|---|---|---|
| Test: faulty decks fixed | 21/96 | 2/96 | 96/96 |
| Test: healthy decks, false alarms | 21/24 | 24/24 | 0/24 |
| Test: class right (faulty) | 26/96 | 27/96 | 84/96 |
| Hard: faulty decks fixed | 1/32 | 0/32 | 30/32 |
| Hard: healthy decks, false alarms | 7/8 | 8/8 | 0/8 |
| Hard: class right (faulty) | 4/32 | 0/32 | 29/32 |
| Unparseable (test + hard) | 19 | 10 | 1 |
| Output tokens (test + hard) | 2.65M | 0.18M | 0.71M |

Flash fixes nearly every deck, so the gap between base Lightning and a strong model is wide on both tiers. One sample per case at its default temperature.

## Qwen3.6-35B-A3B on test and hard, Dec 2

The size peer (35B total, 3B active, like Lightning's 30B-A3B), through OpenRouter on FP8 providers, as none serves BF16. Same prompt and sampling as base Lightning (temperature 1.0, top_p 0.95, 32,768-token cap), thinking on with OpenRouter's `reasoning.max_tokens` 16,384. The providers mostly held that budget: median 8,089 reasoning tokens, 4 of 160 answers past 16,384 (at most 21,131), none cut by the cap.

| | Base Lightning, thinking 16k | Qwen3.6-35B-A3B, thinking 16k | Gemini 3.8 Flash |
|---|---|---|---|
| Test: faulty decks fixed | 21/96 | 40/96 | 96/96 |
| Test: healthy decks, false alarms | 21/24 | 24/24 | 0/24 |
| Test: class right (faulty) | 26/96 | 49/96 | 84/96 |
| Hard: faulty decks fixed | 1/32 | 1/32 | 30/32 |
| Hard: healthy decks, false alarms | 7/8 | 8/8 | 0/8 |
| Hard: class right (faulty) | 4/32 | 11/32 | 29/32 |
| Unparseable (test + hard) | 19 | 1 | 1 |

Qwen fixes about twice as many test decks as base Lightning, but edits nearly every healthy deck too, and on hard it fixes one deck, as Lightning does.

## GPT-OSS-120B on test and hard, Dec 2

The larger open peer, through OpenRouter on BF16 providers. Same prompt and sampling as base Lightning (temperature 1.0, top_p 0.95, 32,768-token cap); OpenRouter offers no thinking budget for it, so its reasoning is bounded by effort `high`. Median reasoning was 7,697 tokens on test and 13,317 on hard, at most 24,623, and no answer reached the cap.

| | Base Lightning, thinking 16k | Qwen3.6-35B-A3B | GPT-OSS-120B, effort high | Gemini 3.8 Flash |
|---|---|---|---|---|
| Test: faulty decks fixed | 21/96 | 40/96 | 42/96 | 96/96 |
| Test: healthy decks, false alarms | 21/24 | 24/24 | 23/24 | 0/24 |
| Test: class right (faulty) | 26/96 | 49/96 | 48/96 | 84/96 |
| Hard: faulty decks fixed | 1/32 | 1/32 | 3/32 | 30/32 |
| Hard: healthy decks, false alarms | 7/8 | 8/8 | 8/8 | 0/8 |
| Hard: class right (faulty) | 4/32 | 11/32 | 7/32 | 29/32 |
| Cost (test + hard) | Modal GPU | $1.24 | $0.41 | $2.95 |

Both open peers fix about twice as many test decks as base Lightning but edit almost every healthy deck, and neither does better than 3 of 32 on hard. Flash alone tells a healthy deck from a faulty one.

## gpt-6.2-astra on hard, Dec 2

The frontier reference, on hard only, through OpenAI's Chat Completions with the participant's key. Same prompt as base Lightning. The API takes no temperature or top_p for this model, so none was sent. Reasoning effort was `medium`, and the token cap was 32,768. At that effort the model barely reasons: 10 of 40 answers used any reasoning tokens, at most 42. Its answers ran a median of 122 tokens, at most 172.

| Hard tier | Base Lightning, thinking 16k | Base Lightning, no-think | Gemini 3.8 Flash | gpt-6.2-astra, effort medium |
|---|---|---|---|---|
| Faulty decks fixed | 1/32 | 0/32 | 30/32 | 31/32 |
| Healthy decks, false alarms | 7/8 | 8/8 | 0/8 | 0/8 |
| Class right (faulty) | 4/32 | 0/32 | 29/32 | 31/32 |
| Output tokens | 697,330 | 54,456 | 185,042 | 4,826 |
| Cost | Modal GPU | Modal GPU | $0.771 | $0.879 |

A frontier model solves nearly all of hard with almost no reasoning. Base Lightning thinks for about 17,000 tokens a case on hard and fixes 1 of 32. gpt-6.2-astra's outputs are a reference only and never training data. All six columns for test and hard: `deckfix/results/comparison_test+hard.md`.

## Healthy-deck rule, Dec 2

A healthy deck now passes only when the answer parses, says `healthy` and edits nothing. Every other answer on a healthy deck is a false alarm, an unparseable one included. Before, any answer without edits passed, so an unparseable answer or a `faulty` verdict with no edits counted as no false alarm. `pilot.py regrade --keep-runs` re-applied the rule to the cached answers, reusing each stored simulator grade, with no new requests. A full re-grade of base Lightning's two modes re-ran OPM Flow on all 320 answers and gave identical grades. Every table above uses the new rule.

| False alarms | Test, old rule | Test, new rule | Hard, old rule | Hard, new rule |
|---|---|---|---|---|
| Base Lightning, thinking | 17/24 | 21/24 | 6/8 | 7/8 |
| Base Lightning, no-think | 23/24 | 24/24 | 7/8 | 8/8 |
| Qwen3.6-35B-A3B | 23/24 | 24/24 | 8/8 | 8/8 |
| GPT-OSS-120B | 23/24 | 23/24 | 8/8 | 8/8 |
| Gemini 3.8 Flash | 0/24 | 0/24 | 0/8 | 0/8 |
| gpt-6.2-astra | - | - | 0/8 | 0/8 |

Base Lightning's thinking mode gained 4 test false alarms and 1 hard: 3 unparseable answers and 2 `faulty` verdicts with no edits. The Dec 1 pilot tables (33 cases) keep the old rule.

## Full LoRA SFT, Dec 2

Halo's ep8 LoRA recipe (`deckfix/sft/full-lora.yaml`) on all 3,998 rows of `sft/rationale/train.jsonl`, thinking off, 3 epochs on one 8xH100 node. LoRA r 32, alpha 64 on attention, Mamba and expert projections; cosine LR from 1e-4 with 10 warmup steps; packing at 16,384 into 737 rows; GA 1, so 93 steps an epoch. Halo folds a Nemotron-H expert adapter only while saving, so there was no cheap adapter-only save to fold later: the run wrote folded saves at the end of epoch 2 (`checkpoint-186`) and epoch 3 (`checkpoint-279`), 63.16 GB each, on the `deckfix-ckpt` volume.

| Epoch | Mean step loss | Mean of its last 10 steps |
|---|---|---|
| 1 | 0.264 | 0.073 |
| 2 | 0.069 | 0.068 |
| 3 | 0.067 | 0.067 |

Both checkpoints were served with vLLM on one H100 and asked all 398 `val` cases with thinking off, 64 in flight, the same sampling as base Lightning (temperature 1.0, top_p 0.95). Test and hard were not asked. Results: `deckfix/results/eval_val_vllm-lightning-sft-e{2,3}-nothink.{json,md}`.

| Val, thinking off | Epoch 2 | Epoch 3 |
|---|---|---|
| Faulty decks fixed | 312/318 | 296/318 |
| Faulty: edited, ran, still wrong | 1/318 | 1/318 |
| Healthy decks, false alarms | 0/80 | 2/80 |
| Class right (faulty) | 314/318 | 299/318 |
| Unparseable | 0 | 0 |
| Median output tokens per answer | 254 | 249 |

| Fixed, by class | c1 | c3 | c4 | c5 | c6 | c8 |
|---|---|---|---|---|---|---|
| Epoch 2 | 52/53 | 52/53 | 53/53 | 53/53 | 49/53 | 53/53 |
| Epoch 3 | 52/53 | 50/53 | 41/53 | 52/53 | 48/53 | 53/53 |

- Val holds only train's classes (healthy, c1, c3, c4, c5, c6, c8): the held-out classes 2 and 7 are test-only and do not appear.
- Epoch 2 is the better checkpoint on val. Epoch 3 calls 12 `c4_unit_swap` decks healthy, which epoch 2 fixes. Epoch 2's misses are four `c6_density_swap` decks called healthy, one rock-compressibility deck edited but not fixed, and one typo deck.
- Val comes from the same generator and classes as train, so these numbers measure fit to the training distribution, not transfer. Transfer is what test (with classes 2 and 7) and hard measure, in the final eval of the chosen checkpoint.
- One sample per case at temperature 1.0.

## SFT epoch 2 on test and hard, Dec 2

The final eval of the chosen checkpoint (`lightning-lora-full/checkpoint-186`, chosen on val), thinking off, served with vLLM on one H100 with the same prompt and sampling as base Lightning. Results: `deckfix/results/eval_test+hard_vllm-lightning-sft-e2-nothink.{json,md}`; all seven columns are in `deckfix/results/comparison_test+hard.md`.

| | Base Lightning, thinking 16k | Base Lightning, no-think | SFT epoch 2, no-think | Gemini 3.8 Flash |
|---|---|---|---|---|
| Test: faulty decks fixed | 21/96 | 2/96 | 70/96 | 96/96 |
| Test: edited, ran, still wrong | 23/96 | 52/96 | 1/96 | 0/96 |
| Test: healthy decks, false alarms | 21/24 | 24/24 | 0/24 | 0/24 |
| Test: class right (faulty) | 26/96 | 27/96 | 73/96 | 84/96 |
| Hard: faulty decks fixed | 1/32 | 0/32 | 6/32 | 30/32 |
| Hard: healthy decks, false alarms | 7/8 | 8/8 | 0/8 | 0/8 |
| Hard: class right (faulty) | 4/32 | 0/32 | 6/32 | 29/32 |
| Unparseable (test + hard) | 19 | 10 | 0 | 1 |
| Output tokens (test + hard) | 2.65M | 0.18M | 41,000 | 0.71M |

| Test, fixed by class | c1 | c2 (held out) | c3 | c4 | c5 | c6 | c7 (held out) | c8 |
|---|---|---|---|---|---|---|---|---|
| Base Lightning, thinking 16k | 3/12 | 9/12 | 1/12 | 0/12 | 7/12 | 0/12 | 0/12 | 1/12 |
| SFT epoch 2, no-think | 12/12 | 0/12 | 12/12 | 12/12 | 12/12 | 10/12 | 0/12 | 12/12 |

- On the six trained classes SFT fixes 70 of 72 test decks, and it keeps every healthy deck on both tiers, where base Lightning edits nearly all of them. Its answers run a median of 239 tokens.
- On the held-out classes it fixes nothing. `grid_and_wells` (c2) falls from 9 of 12 with base thinking to 0: SFT calls 6 of them healthy and names the class on 3 without fixing them. `viscosity_scale` (c7) was 0 of 12 before and stays 0, 11 called healthy. Training taught "healthy unless one of the six trained patterns", which is what GRPO has to undo.
- On hard it fixes 5 of 8 decks with the contact one layer off, 1 of 8 two-fault decks (it was trained on one fault a deck), and none of the water-endpoint or unit-slip decks, calling most of them healthy.
- One sample per case at temperature 1.0.

## Held-out gap plan, Dec 2

A plan, not a run: nothing here launches until the participant approves. SFT epoch 2 fixes 70 of 72 test decks of the trained classes, 0 of 24 of the held-out classes 2 and 7, and 6 of 32 hard decks.

### Diagnosis

- **Not a healthy-share skew.** Healthy decks are 20% of every split: 800 of 3,998 train rows, 80 of 398 val, 24 of 120 test.
- **The rationales are not audits.** A faulty target states the one failing check, then one or two passing ones; a healthy target samples three or four passing checks (`rationale.build`, median 80 words). No target walks the whole deck.
- **The held-out checks only ever pass in train.** 675 train targets say the grid and wells agree, 678 that the viscosities are plausible, 681 that the water endpoint matches the core. None says any of them fails, since c2, c7 and the hard tier's c9 are not in train.
- **SFT reads the numbers, then pastes the passing sentence.** It cites a water viscosity of 0.000514 cP and an oil viscosity of 0.001092 cP and calls them plausible; it writes "Grid and wells agree" for a producer at I = 12 in an 11-column grid. 6 of 12 c2 and 4 of 12 c7 rationales assert the held-out check passes. On the three c2 crash decks it names, it has no fix: it rewrites PORO or scales PERMX instead of DIMENS. All 777 crashed-run targets in train are c1 or c3.
- **Both causes, the template first.** Base Lightning fixed c2 9 of 12 only with thinking: all 6 `dimens_mismatch` decks, whose log names the error, and 3 of 6 `completion_outside`, at a median of 16,500 output tokens; with thinking off it fixed none. c7 is 0 of 12 in every Lightning run. So thinking off costs c2, but SFT's own failure is per check: a check that never fails in training becomes a sentence that always passes.

### Levers

| Lever | What | Expected effect | Cost | Risk |
|---|---|---|---|---|
| a. New training classes | 4 new injectors, each with a check that can fail, sorted and self-checked with OPM: `porosity_scale` (PORO in percent), `well_controls` (producer BHP limit above initial pressure), `thickness_scale` (DZ 10 times off the brief's gross thickness; it replaced `schedule_length`, since the grader refuses every TSTEP edit and a schedule fault would have no passing fix), `phase_declaration` (WATER missing from RUNSPEC, a crash). Optional fifth: `saturation_order` (SWOF Sw not increasing), dropped if judged too close to hard's c9. Kept away from PVTW and PVDO viscosity columns, DIMENS, COMPDAT and WELSPECS geometry (c2, c7), SWOF endpoint values, and the hard tier's unit factors and contact moves. | Thirteen checks become seventeen, more of them failing sometimes: the strongest push from "paste" to "judge". Transfer to c2 and c7 is not assured. | Local: about 2 days for 4 classes with sort, check and rationale tests, done by Dec 5. Feeds one re-SFT. | Near-copies would leak; the review above is the guard. |
| b. Checklist rationale | Every target walks the same full checklist in a fixed order, each check with its numbers and an explicit comparison to the brief or a stated range ("water viscosity 0.551 cP; brine runs 0.2 to 1.5 cP"), then the verdict. | Removes the shortcut of citing only the failing check; each number meets a comparison. | Local. Answers about 250 to 550 tokens (now 254); training tokens up about 12%, as the prompt dominates. | Ranges for the held-out quantities are domain knowledge, not the fault; the model can still paste the comparison. |
| c. Two-fault decks in train | The dataset's existing two-fault builder, restricted to trained classes (5, 6, 8 and the new ones, never 7), about 10% of rows. | Hard two-fault decks (1 of 8 now); teaches checking on after the first fault. | Local, hours. | Low. |
| d. Thinking on | Targets carry the checklist of (b) inside `<think>`, built from ground truth, answer after. | A scripted think block is the same template in another place; base's c2 gains came from long free reasoning. | Serving about 600 tokens a case against base thinking's 16,500. | Likely replaces the base's reasoning. Run only a probe: epoch 2 with thinking on, on val (about $1). |
| e. Healthy balance, "unknown class" | No change. | The 20% share matches eval. Grading credits a fix whatever the class name, so an "anomaly, class unknown" label adds nothing. | - | - |
| f. Offline GRPO | Policy samples, OPM-graded rewards, Halo's offline GRPO recipe. | No signal where the policy is always right (98% of val now) or never sampled (c2, c7 held out). Useful only on prompts with pass@8 between 1 and 7: new classes and two-fault decks after a re-SFT. | Sampling on one H100 about $1; OPM grading local, about 1.5 s a grade, so 8,000 grades take about 3.5 hours; training 8xH100 about $10-15 (an estimate). | Comes after a re-SFT; before it, there is little to learn from. |

### Transfer check on val

Hold one new class (`well_controls`) out of train entirely and put about 53 of its decks in val only. Val then measures transfer to an unseen class beside fit to the trained ones. Checkpoints are chosen on that probe first, fit second. Test and hard stay for the final eval.

### Recommended sequence

| When | Step | Modal cost |
|---|---|---|
| Dec 2 (done) | Build levers a, b, c locally: injectors, checks, OPM sort and self-check, checklist rationales passing `test_rationale.py`, rebuilt train and val with the probe class, audit, token lengths ([Re-SFT data build](#re-sft-data-build-dec-2)). | $0 |
| Dec 4 | Score SFT epoch 2 on the new val: its baseline on the probe and the new classes. | about $0.40 |
| Dec 4 | General check ([General-skills guard](#general-skills-guard-dec-3)): base Lightning and SFT epoch 2, both thinking modes. Test the OPM install in the vLLM image on a Modal CPU container. | about $2-3, plus cents |
| Dec 4 | Replay rows: base Lightning's own answers to 1,380 public prompts through OpenRouter BF16 (OpenRouter credit, not Modal). | about $0.45, cap $2 |
| Dec 4 (done) | Re-SFT from base on the 6,000 rows plus 1,060 replay rows (`deckfix/sft/resft-lora.yaml`), 2 epochs with a save at each. | about $11.4 |
| Dec 4 (done) | Score both saves on val and on the general check; epoch 2 chosen ([Re-SFT and the checkpoint choice](#re-sft-and-the-checkpoint-choice-dec-4)). | about $3.8 |
| Dec 5 (done) | Thinking-on check on the probe ([Thinking on, Dec 5](#thinking-on-on-the-probe-dec-5)). | about $1.6 |
| Dec 6-9 | Offline GRPO from re-SFT epoch 2, thinking off, on prompts with mixed pass@8; score on val. Waits for the participant. | about $12-17 |
| Dec 10 | Choose on val (probe first), final eval on test and hard. | about $0.30 |
| Dec 11-12 | Write-up (HF Space or Lovable, public, team lead named, "Platforms used"), public HF dataset and model repos with Halo cards, manifest and `SUBMISSION.md`, public fork matching the private repo, X post draft for the participant, trajectories ([Submission checklist](#submission-checklist-organizers-how-to-submit-participant-guide-and-discord-faq-read-dec-5-and-dec-7)). | $0 |
| Dec 13 | Buffer. The deadline is 11:59 PM Pacific (Dec 14, 1:59 AM Central). | $0 |

With the $200 credit the whole sequence is about $33-40. Without it, about $8.7 of Starter credit is left by the ledger, not re-checked: re-check the billing page, then run only the re-SFT as one epoch with a single save (`deckfix/sft/resft-lora-1epoch.yaml`, about 14 min, about $8) and the final eval (about $0.35), and skip GRPO. That leaves no room for val scoring; with one save there is no choice for val to make.

## Re-SFT data build, Dec 2

Levers a, b and c of the plan, built and checked locally at $0. The participant approved the local build; nothing on Modal runs until they confirm the $200 credit is on the account.

### New classes

| Class | Variants | Run | Fix | Check that can fail |
|---|---|---|---|---|
| `porosity_scale` (10) | PORO in percent (x100), or 10 times low | completes, off the reference | scale PORO by 0.01 or 10 | PORO range against the brief's porosity range |
| `well_controls` (11), val only | producer BHP limit 1.2 times the initial pressure, or 10 times its value | completes, producer cannot flow | rewrite WCONPROD | WCONPROD's BHP limit against the brief's pressure |
| `thickness_scale` (12) | DZ 10 times high or low | completes, off the reference | scale DZ by 0.1 or 10 | sum of the DZ layer means against the brief's gross thickness |
| `phase_declaration` (13) | WATER deleted, or renamed GAS | crashes ("SWOF declared but WATER is missing") | insert WATER after OIL, or rename GAS to WATER | RUNSPEC phases against the oil-water brief and the SWOF and PVTW tables |

- The eval prompt's class list is unchanged, so the frozen test and hard prompts stay byte-identical. The new classes live in `faults.EXTRA_CLASSES`, and train targets name them though the prompt does not list them. Grading credits a fix whatever class it names.
- `well_controls` appears in no train row. Its 54 val decks measure transfer to an unseen class, and checkpoints are chosen on them first.
- Every variant passed the OPM self-check on 8 sample seeds before the full build.

### Checklist rationales

- Every target reads the run first. It then walks the same 17 checks in a fixed order (structure, phases, units, grid, top, thickness, porosity, perm, krw, viscosity, bo, density, rock, pressure, contact, injection, producer), each with its numbers and its comparison, then the verdict and the fix.
- Viscosity now states plausible ranges (dead oil 0.5 to 1,000 cP, brine 0.2 to 1.5 cP), and the grid check names the producer's completion against NX and NY.
- `test_rationale.py` passes on all 6,674 cases (train, val, test, hard). Every cited number is in the prompt, the fix, a stated constant, or a recorded ratio, difference, percentage or sum, and a derived number may build on an earlier one (thickness: the ratio of the DZ sum to the brief).
- Rationales run 247 to 339 words, median 286 (they were a median of 80): 625 Lightning tokens, max 735.

### Splits

| Split | Seeds | Cases | Healthy | Per class | Two-fault | Probe c11 | Audit / repair | Dropped |
|---|---|---|---|---|---|---|---|---|
| train | 10000–17557 | 6,000 | 1,200 | 480 each of c1, c3, c4, c5, c6, c8, c10, c12, c13 | 480 | 0 | 4,792 / 1,208 | 322 |
| val | 20000–20662 | 514 | 100 | 36 each | 36 | 54 | 424 / 90 | 29 |

- Two-fault decks in train and val draw two of classes 5, 6, 8, 10 and 12, one keyword each (PERMX, DENSITY, EQUIL, PORO, DZ); every fix alone fails the grader. Hard keeps its own mix (5, 6, 7, 8), so its two-fault decks with trained classes are now in distribution, and those with class 7 are not.
- Every drop is a convergence deck whose unfixed run passes the grader. The first val build came in 2 short at 1.6 seeds per kept case (42% dropped); class 3 now gets 1.9.
- The old train, val and SFT files stay outside git as `train-v1`, `val-v1` and `sft-v1`: the SFT epoch 2 checkpoint was trained and scored on them.

### Audit (`deckfix/splits/audit.json`)

- **Lookup baseline on val**, given the true class: 117 of 414 faulty decks.
  - The new scale classes sit near a coin flip, as `permeability_scale` does: `porosity_scale` 20/36, `thickness_scale` 19/36, `phase_declaration` 18/36, `permeability_scale` 22/36.
  - Each picks one of two fixes that the brief or the log settles.
  - `well_controls` is 0/54: no train fix to copy, and every body differs.
  - On hard: 0/32.
- **Constant fixes.** The new constant fixes are `phase_declaration`'s insert of WATER and its GAS-to-WATER rename. They join the unit-keyword renames and `deck_structure`'s typo rename and SWOF move, all syntax.
- **Overlap.** Every case has its own base deck and parameter set, and no split shares one with another. Each eval deck's nearest train deck has Jaccard median 0.08 and max 0.14, the same as train decks' own nearest neighbours (0.08, 0.12).
- **Brief facts.** The brief states each new fault's deciding fact, and it varies by case: gross thickness (259 and 267 distinct values across 357 and 361 DZ decks) and the datum pressure for the BHP limit. Porosity and the phases settle by definition: a fraction, and an oil-water flood.

### SFT rows and configs

- `sft.py build`: `rationale/train.jsonl` holds 6,000 rows (45 MB) and `val.jsonl` 514, outside git (manifest `deckfix/splits/sft.json`).
- Rendered with Lightning's template: median 3,249 tokens a row, p95 3,434, max 4,789. The trained part has median 708 and max 1,127.
- One epoch is 19.4M tokens (it was 11.2M). At the full SFT's measured 43,000 tokens/s across the node, that is about 7.5 minutes of training an epoch.
- `deckfix/sft/resft-lora.yaml`: 2 epochs, about 150 steps each, folded saves at epochs 1 and 2 (`save_steps: 0.5` plus the end save), output `lightning-lora-resft`. About 23 min of container, about $13; launch with a 30-minute timeout.
- `deckfix/sft/resft-lora-1epoch.yaml`: the fallback, 1 epoch with one save at the end, about 14 min, about $8.
- `sft_modal.py::check_config` now simulates saves for each config's own epoch count; it runs on a Modal CPU container, so it waits with the rest.

## General-skills guard, Dec 3

The organizers' FAQ (Dec 3): a post-train that loses general skill loses points. Their check covers instruction following, general knowledge, math and tool use on private sets. This guard is our own check against drift from base Lightning, not a claim about their sets. Built and tested offline at $0; nothing has been asked of a model yet.

### Eval harness (`deckfix/src/general.py`)

| Suite | Source, licence | Items | Grading |
|---|---|---|---|
| `ifeval` | `google/IFEval`, Apache-2.0 | 300 of 541 | lm-eval 0.4.13's instruction checkers, prompt-level strict |
| `mmlu_pro` | `TIGER-Lab/MMLU-Pro` test, MIT | 280, 20 from each of the 14 categories | the last "The answer is (X)" against the key, zero-shot chain of thought |
| `gsm8k` | `openai/gsm8k` test, MIT | 250 of 1,319 | the number after the last `####` (else the last number) against the key |
| `bfcl` | BFCL v3 `simple` and `multiple`, Apache-2.0 | 100 + 100 | BFCL's AST check on native tool calls: one call, the right function, declared arguments only, required ones present, each value among the accepted ones |

- The subsets are drawn with seed 0 at pinned dataset revisions and committed in `deckfix/general/` (1 MB; revisions in `sources.json`). `general.py check` grades every reference answer right and every empty or altered one wrong, on all 730 gradable items.
- `general.py eval` asks a `vllm-*` route, with `-nothink` and `@SEED` as the deck eval takes them, and caches every answer. Run through `modal_eval.sh` with `DECKFIX_SCRIPT=general.py`. An offline run against a fake server went through all 1,030 items in both modes. A constant answer scored chance on MMLU-Pro (24/280) and 0 on BFCL, and every request carried its own seed.
- Serving changes (`serve_modal.py`): the Nemotron-H family's tool parser (`--enable-auto-tool-choice --tool-call-parser qwen3_coder`), which acts only on requests that carry tools, and `DECKFIX_MAX_NUM_SEQS` (default 64; 256 for this check). The parser is the family's per Halo's docs and untested on Lightning: the first run's BFCL answers show whether calls parse.

**Modes.** Lightning's chat template turns thinking on unless a request turns it off, so a general check that calls the served model as it comes runs thinking on. That is the mode the floor is held in. Thinking off is scored too, since the deck task runs in it and SFT trained only that mode.

**Cost, not run.** About 1,030 requests a model and mode. Thinking off is about 0.4M output tokens, a few minutes. Thinking on is an assumed 1.5-2.5k tokens an answer, so 1.5-2.6M tokens, or 8-15 minutes at an assumed 3,000 tokens/s over 256 sequences (1,350 was measured at 64 with 3k-token prompts). With startup, about 15-22 minutes of H100 a model for both modes, about $1-1.5. Base and SFT epoch 2: about $2-3. Each later checkpoint the same, or about $0.4 with thinking off alone.

### Replay rows for the re-SFT

General prompts whose targets are base Lightning's own answers, mixed into the re-SFT so the update keeps the base behaviour on them. Self-distillation, never frontier outputs.

- **Share: 15% of rows** (about 1,060 beside the 6,000 deck rows).
  - A deck row's trained part is a median of 708 tokens. A replay answer runs about 450 tokens with thinking off and about 2,500 with it on.
  - So 15% of rows is about 22% of the trained tokens.
  - 10% leaves the thinking-on half with about 350 rows. 20% adds cost and dilutes the 480-row classes further.
  - The two saves (epochs 1 and 2) show the drift either way.
- **Sources**, all licensed for republishing on HF, none from an eval set we score:

| Skill | Source, licence | Rows kept | Prompts asked |
|---|---|---|---|
| Instruction following | `allenai/tulu-3-sft-personas-instruction-following`, ODC-BY | 300 | 390 |
| Chat and knowledge | `HuggingFaceH4/ultrachat_200k` first turns, MIT | 260 | 340 |
| Math | `openai/gsm8k` train (150) and `EleutherAI/hendrycks_math` train (100), MIT | 250 | 330 |
| Tool calling | `NousResearch/hermes-function-calling-v1` single-turn, Apache-2.0 | 250 | 320 |

- **Generation.** Half the prompts thinking on, half off, at the eval's sampling (temperature 1.0, top_p 0.95). Each answer is kept only if:
  - it finished (no cap cut);
  - its reasoning fits the 16,384-token budget we serve with, which OpenRouter's BF16 providers do not enforce;
  - a math answer matches the key;
  - a tool call parses and matches the dataset's reference call.
  - Prompts within 13-gram overlap of any general-eval item are dropped first.
- **Cost via OpenRouter, BF16 providers** ($0.06-0.07 in, $0.16-0.20 out per 1M tokens):
  - About 0.5M input tokens (tool schemas are most of it) and about 2.1M output tokens: about $0.45.
  - If every thinking answer hit the 32,768 cap: about $4.6. The spend rules' smoke, estimate and $2 cap apply.
  - The OpenRouter key has about $7.3 left of its $12 limit.
  - The same batch on Modal with our server would be about 35 min of H100, about $2.4.
  - Not generated: it waits for the participant's approval of the spend.
- **To check before generating.** Lightning's template writes `reasoning_content` as `<think>...</think>` before the answer. Halo's SFT render (`halo/data/chat_render.py`) has to keep that field on a thinking row; render one row in `check_config` (CPU, cents) first. The manifest lists the generator: `openrouter: nvidia/nemotron-3.5-lightning`.
- **Training cost.** About 2.0M tokens an epoch more (21.4M), about 1.5 min of container over two epochs, about $1.

**LoRA settings.** Keep r 32, alpha 64, LR 1e-4, 2 epochs.
- The replay rows are the drift control.
- The epoch-1 save is the lower-drift fallback, and the general check reads both saves.
- A lower LR or rank, chosen without a measurement, would trade task fit for a guess.
- If the epoch-1 save already fails the floor, the next lever is LR 5e-5 with the same rows.

### Checkpoint choice

On val, in order:
1. **General floor.** In thinking-on mode, the mean over the four suites at most 3 points below base, and no suite more than 8 points below. 8 points is about 2.5 standard errors at these sizes, one sample a case. A checkpoint under the floor is out.
2. **Transfer.** `well_controls` probe decks fixed (54).
3. **Fit.** Val decks handled correctly. Within 3 decks on the probe, fit decides.

Thinking-off general scores are reported beside them and decide nothing alone. Test and hard stay for the final eval of the chosen checkpoint.

## General check, replay rows and the epoch 2 val baseline, Dec 4

Run after the participant confirmed the Modal credit. Spend is in the ledger.

### General check: base Lightning and SFT epoch 2

One H100 per model, 256 in flight, seed 0, `general.py eval` through `modal_eval.sh`. Results in `deckfix/results/general/`.

| Suite | Base, thinking on | SFT e2, thinking on | Base, thinking off | SFT e2, thinking off |
|---|---|---|---|---|
| IFEval (300) | 91.3% | 91.0% (-0.3) | 69.3% | 64.7% (-4.6) |
| MMLU-Pro (280) | 80.0% | 78.9% (-1.1) | 73.9% | 71.4% (-2.5) |
| GSM8K (250) | 95.6% | 94.8% (-0.8) | 93.6% | 92.4% (-1.2) |
| BFCL (200) | 89.5% | 87.0% (-2.5) | 75.5% | 71.5% (-4.0) |
| Mean | 89.1% | 87.9% (-1.2) | 78.1% | 75.0% (-3.1) |

- **Floor.** Epoch 2 passes it: the thinking-on mean is 1.2 points under base and no suite is more than 2.5 under. Thinking off loses more (IFEval -4.6, BFCL -4.0), which fits SFT having trained only that mode. The replay rows are meant for this.
- **Tool parser.** `qwen3_coder` works on Lightning. With thinking on, 199/200 base BFCL answers carry a parsed call, and with it off 168/200. No answer holds an unparsed `<tool_call>` in its text. No request errors in 4,120 answers.
- **Cost and time.** Base thinking on produced 2.50M output tokens: median 851, p95 11,215, 4 answers at the 32,768 cap. At about 2,500 tokens/s that took 16.5 min, and the long tail set the wall time. The first base run stopped at its $1.80 cap with one thinking answer left. The resume paid a second load (198 s) and took 494 s for thinking off. SFT e2 took 762 s thinking on and 335 s off. A checkpoint's full general check is about 30 min of H100, about $2.1 to $2.5, not the $1 to $1.5 estimated.

### SFT epoch 2 on the new val (thinking off)

`deckfix/results/eval_val_vllm-lightning-sft-e2-nothink@0.{json,md}`: 309/514 handled correctly, 210/414 faulty fixed, 1/100 false alarms.

| Class | Fixed | Class | Fixed |
|---|---|---|---|
| c1 deck_structure | 36/36 | c10 porosity_scale (new) | 1/36 |
| c3 pvt_shape | 33/36 | c11 well_controls (probe) | 0/54 |
| c4 unit_swap | 36/36 | c12 thickness_scale (new) | 0/36 |
| c5 perm_scale | 36/36 | c13 phase_declaration (new) | 0/36 |
| c6 density | 32/36 | two-fault (new mixes) | 0/36 |
| c8 contact_depth | 36/36 | healthy kept | 99/100 |

This is the baseline the re-SFT has to beat on the probe and the new classes. One open question: the val pass ran 905 s with 64 threads while its requests' latencies sum to 5,338 s, so only about 6 were in flight on average. The Dec 2 val runs did not show this. It was one request: a connection the proxy dropped waited out the 600 s client timeout. `modal_eval.sh` now sets 200 s, past Modal's 150 s answer-or-redirect window, and the re-SFT val passes took 263 and 281 s.

### Replay rows

- **Built** with `deckfix/src/replay.py`: `fetch` drew 1,380 prompts from the pinned sources (sources and revisions in `deckfix/replay/sources.json`). 6 prompts were dropped for 13-gram overlap with the general eval. `generate` asked base Lightning on OpenRouter (BF16) at temperature 1.0 and top_p 0.95, seed 0, half with thinking on. `build` kept the answers that passed the filters.
- **Render check first** (`sft_modal.py::check_render`, CPU). Every one of the 7,060 training rows goes through Halo's `build_chat_row_processor` with `tools_field: tools` from a single Arrow load. Each rendered row extends the generation prompt of its own mode. Thinking rows train `<think>\n` + reasoning + `</think>` + answer. Tool rows train the template's `<tool_call>` blocks. Deck rows are unchanged.
- **Filter changes from the design.**
  - Hermes reference calls often invent values or call tools that need an earlier result. So a tool answer is kept when every call names a declared tool with only declared arguments and every required one, its first call is the reference's first function, and every function it calls is in the reference. Values are not compared.
  - The math prompts ask for no format. A math answer is kept when its boxed answer, last bold span or last line equals the key after normalization, or equals it as a number.
- **Kept, per source:**

| Source | Kept / target | Thinking on | Dropped |
|---|---|---|---|
| tulu-3 personas IF | 300/300 | 148 | 4 reasoning over 16,384 tokens, 1 row over max_length, 85 past the target |
| ultrachat_200k | 260/260 | 131 | 1 over max_length, 79 past the target |
| gsm8k train | 150/150 | 84 | 24 wrong answers |
| hendrycks_math train | 100/100 | 55 | 44 wrong, 3 over budget, 1 cut by the cap, 1 over max_length |
| hermes function calling | 250/250 | 119 | 27 calls that do not fit |

- **Files.** 1,060 replay rows (7.0 MB) and `rationale/train+replay.jsonl` (7,060 rows, 52.3 MB, shuffled with seed 0), both hashed in `deckfix/splits/sft.json`. 537 of the 1,060 rows carry reasoning; 250 carry tool calls.
- **Cost.** $0.414 for 1,380 answers: thinking on about $0.0005 an answer, off $0.0001.

## Re-SFT and the checkpoint choice, Dec 4

`resft-lora.yaml` from base on the 7,060 rows: 326 steps, train loss 0.104, no row over max_length. Saves `lightning-lora-resft/checkpoint-163` (epoch 1) and `checkpoint-326` (epoch 2). Each save was served on one H100 by `src/score_ckpt.py` through `modal_eval.sh`: the general check in both modes, then val with thinking off, all at seed 0. Results in `deckfix/results/general/` and `deckfix/results/eval_val_vllm-lightning-resft-e{1,2}-nothink@0.*`.

### General check

| Suite | Base on | Re-SFT e1 on | Re-SFT e2 on | Base off | Re-SFT e1 off | Re-SFT e2 off |
|---|---|---|---|---|---|---|
| IFEval (300) | 91.3% | 93.0% (+1.7) | 92.0% (+0.7) | 69.3% | 68.0% (-1.3) | 70.3% (+1.0) |
| MMLU-Pro (280) | 80.0% | 78.2% (-1.8) | 79.3% (-0.7) | 73.9% | 74.6% (+0.7) | 70.4% (-3.5) |
| GSM8K (250) | 95.6% | 96.4% (+0.8) | 93.6% (-2.0) | 93.6% | 92.0% (-1.6) | 92.8% (-0.8) |
| BFCL (200) | 89.5% | 90.0% (+0.5) | 85.0% (-4.5) | 75.5% | 84.0% (+8.5) | 86.5% (+11.0) |
| Mean | 89.1% | 89.4% (+0.3) | 87.5% (-1.6) | 78.1% | 79.7% (+1.6) | 80.0% (+1.9) |

Both saves pass the floor. Epoch 2's BFCL with thinking on is its largest drop, 4.5 points, inside the 8. With thinking off both saves beat base on the mean, where SFT epoch 2 lost 3.1: the replay rows did their job there, and on BFCL off they gained 8.5 and 11 points.

### Val (thinking off)

| Class | SFT e2 | Re-SFT e1 | Re-SFT e2 |
|---|---|---|---|
| c1 deck_structure | 36/36 | 36/36 | 36/36 |
| c3 pvt_shape | 33/36 | 31/36 | 31/36 |
| c4 unit_swap | 36/36 | 36/36 | 29/36 |
| c5 perm_scale | 36/36 | 36/36 | 36/36 |
| c6 density | 32/36 | 23/36 | 25/36 |
| c8 contact_depth | 36/36 | 32/36 | 34/36 |
| c10 porosity_scale (new) | 1/36 | 35/36 | 34/36 |
| c11 well_controls (probe) | 0/54 | 0/54 | 0/54 |
| c12 thickness_scale (new) | 0/36 | 35/36 | 36/36 |
| c13 phase_declaration (new) | 0/36 | 34/36 | 35/36 |
| two-fault | 0/36 | 27/36 | 30/36 |
| healthy kept | 99/100 | 89/100 | 98/100 |
| Handled correctly | 309/514 | 413/514 | 424/514 |

- **Transfer is nil.** Neither save fixes a probe deck. Epoch 2 calls 49 of the 54 healthy and names a trained class on the other 5. The new classes were learned as classes, not as the habit of checking a deck against its brief.
- **Where the saves differ.** Epoch 1 flags 11 healthy decks (6 as `fluid_density`, 5 as `thickness_scale`). Epoch 2 flags 2 and instead calls 6 c4 and 11 c6 decks healthy. c6 lost 7 to 9 decks from SFT epoch 2 in both saves, nearly all called healthy.
- **Choice: epoch 2 (`checkpoint-326`).** Both pass the floor and tie on the probe (0 and 0), so fit decides: 424 against 413.

## Thinking on, on the probe, Dec 5

The question: does thinking catch what thinking off misses, above all the 54 `well_controls` probe decks? Base Lightning with a 16k thinking budget had fixed 9 of 12 c2 decks on test that every no-think model missed. The participant approved a check of about $1.5, capped at $2.5.

Base Lightning and re-SFT epoch 2, thinking on, seed 0, a 16,384-token thinking budget and a 32,768-token cap as in the Dec 2 baseline, one H100 each, on val only. Both answers came near the full budget on every deck, so the full stratified sample (8 decks of each class, 142 in all) would have cost about $1.7 a model. It was cut to the 54 probe decks plus 8 healthy decks picked with seed 0. Results in `deckfix/results/eval_val_vllm-lightning-{base,resft-e2}@0.{json,md}` (62 decks each).

| | Base, thinking on | Re-SFT e2, thinking on | Re-SFT e2, thinking off (full val) |
|---|---|---|---|
| Probe fixed | 0/54 | 0/54 | 0/54 |
| Probe called healthy | 1 | 17 | 49 |
| Probe edits to `WCONPROD` | 4 | 5 | 0 |
| Healthy flagged | 8/8 | 5/8 | 2/100 |
| Unparseable | 9 | 2, and 8 more with no `verdict` | 0 |
| Cut by the 32,768 cap | 3 | 0 | 0 |
| Output tokens, median / p95 | 16,568 / 18,775 | 16,933 / 17,400 | 698 / about 1,000 |
| Thinking at the 16,383 budget | 60 of 62 | 54 of 62 | - |
| Decode, 62 in flight | 2,150 tokens/s | 2,456 tokens/s | - |

- **Thinking fixes no probe deck.** Base names a trained class on almost every probe deck (`grid_and_wells` 18, `contact_depth` 11, `relperm_endpoint` 9). Epoch 2 calls 17 healthy and spreads the rest over trained classes.
- **The right lever, a value the brief does not give.** With thinking, epoch 2 lowered the producer's minimum BHP on 4 probe decks (to values from 400 to 1,000 in the deck's units), the right edit, while thinking off never touched `WCONPROD`. Each one failed the reference gate on WBHP:PROD (normalized error 0.98 against the 0.05 tolerance). The clean deck sets that limit 100 bar (1,450 psi) below the initial pressure (`gen.py`), a value the brief never states: the brief says only "liquid-rate control". So a probe fix has to copy the generator's convention, which every training deck shows in its `WCONPROD` line but no brief explains. The probe measures transfer of the habit and of that convention together.
- **Thinking breaks the trained format.** Epoch 2 trained the deck task with thinking off only; with thinking on, 8 of its 62 answers drop the `verdict` field and 2 are not valid JSON. Base produced 9 unparseable answers.
- **False alarms go up.** Base flags all 8 healthy decks and epoch 2 flags 5, against 2 of 100 for epoch 2 with thinking off.
- **Cost.** About 17k output tokens a deck against about 700, roughly 24 times the decode for no gain here.

**Recommendation.** GRPO trains and evaluates with thinking off: thinking-on rollouts cost about 24 times more and earned nothing on the probe. The eval's headline mode stays thinking off, and thinking on stays a reported side row as for base. Separately, the probe's reference fix depends on a constant the brief does not state. A change to the brief or the grader, or a probe class whose fix the brief settles, would be a design change, and is left to the participant.

## Probe brief fix, Dec 5

The design rule (Nov 27): every silent fault has one correct fix, settled by physics, units or a fact the brief states. `well_controls` broke it, as the thinking-on check found: the clean limit is 100 bar under the initial pressure and no brief said so. Approved by the participant with GRPO.

- **Change.** `gen.generate(producer_bhp=True)` adds one sentence to the brief: "The well plan sets the producer's minimum bottom-hole pressure at {value} {unit}." `dataset.build_one` sets it for the probe groups only. Val was rebuilt: the 54 c11 case files changed (brief and prompt only) and the other 460 are byte-identical. `splits/val.json`, `rationale/val` and `plain/val` in `splits/sft.json`, and the audit's brief-fact row for the two c11 variants were updated.
- **Train and test are unchanged.** No training class turns on the producer's limit, so train's briefs never needed the sentence, and its rows stay as SFT saw them. So the probe's briefs carry one sentence the training briefs never had. That is a hint a careful reader of the brief may follow, the same as any other stated fact.
- **Local check, $0** (54 decks): the stated value equals the clean deck's limit on all 54, and an edit setting the limit to that value passes the grader on all 54, as stated and rounded to a whole number.
- **Held-out classes against the rule** (read from the injectors only, no answers opened): c2 yes (the brief's layer count and the producer's corner settle both variants); c7 yes (Pa.s in place of cP, a unit factor); c9 yes (the core-analysis water endpoint is in the brief); the unit slip yes (each of its four variants is a unit factor against a stated depth, pressure, API gravity, or the deck's own production rate); hard's contact one layer off yes (the logged contact). The two-fault decks combine classes that each pass.
- **Thinking-on answers, regraded at $0.** The 5 cached epoch 2 thinking-on edits to `WCONPROD` still fail: they set 400 to 1,000, and the brief now contradicts each of those.

### Re-SFT epoch 2 on the rebuilt probe (thinking off)

`deckfix/results/probe-brief/eval_val_vllm-lightning-resft-e2-nothink@0.{json,md}`, 54 decks, seed 0.

| | Old brief | Brief with the limit |
|---|---|---|
| Probe fixed | 0/54 | 11/54 |
| `prod_bhp_x10` fixed | 0/21 | 10/21 |
| `prod_bhp_above_initial` fixed | 0/33 | 1/33 |
| Edits to `WCONPROD` | 0 | 14 |
| Called healthy | 49 | 31 |

The fixes come almost all from the 10-times variant, where the stated limit and the deck's differ by a factor of 10. A limit set 20% above the initial pressure goes unnoticed: the checklist's producer check, which every training rationale walks, states the limit is below the initial pressure in 28 of those 33 answers, although it is above it. The model names no class right, since `well_controls` is not in the eval's class list. Cost about $0.50, a killed first start included.

## Offline GRPO, Dec 7

Run on the participant's go-ahead in the working session. Thinking off throughout, seed 0.

- **Prompts** (`src/grpo.py select`, `deckfix/grpo/prompts.json`): 960 train decks, none from val, test or hard. c6, c4 and healthy 160 each, two-fault 200, and 40 each of c1, c3, c5, c8, c10, c12 and c13.
- **Sampling:** re-SFT epoch 2 served on one H100, 8 answers a prompt at temperature 1.0, graded locally with OPM. pass@8 over the 960: 1:5, 2:8, 3:18, 4:35, 5:57, 6:128, 7:233, 8:476. The 484 prompts with pass@8 from 1 to 7 are the training groups (`src/grpo.py build`, manifest `deckfix/splits/grpo.json`): c6 125, two-fault 125, c4 105, healthy 50, c5 20, c3 17, c8 14, c10 12, c13 11, c12 3, c1 2.
- **Training** (`grpo/grpo-lora.yaml`, Halo's `scripts/training/grpo/offline.py`): LoRA r32 on epoch 2's merged weights, `loss_type: dapo`, the default `quantile_norm` advantage, reward 1 for an answer the grader accepts and 0 otherwise. **No KL term (`kl_beta: 0`) and no replay rows**: offline GRPO takes only grouped answers with rewards, and the general check below guards general skill. 1 epoch, 60 steps of 64 answers, LR 2e-5 cosine, 4.6 min on 8xH100 with EP 8. Saved `lightning-grpo/checkpoint-60`, merged. Per-token mean log-prob of failed answers went from -0.024 (steps 1-10) to -0.056 (steps 51-60), and of passing answers from -0.037 to -0.049.

### Result

Scored by `src/score_ckpt.py` like the re-SFT saves. Epoch 2's column is on the rebuilt val: its old 424/514, with the probe rescored on the new briefs (11 in place of 0), is 435/514.

| Class | Re-SFT e2 | GRPO |
|---|---|---|
| c1 deck_structure | 36/36 | 31/36 |
| c3 pvt_shape | 31/36 | 14/36 |
| c4 unit_swap | 29/36 | 19/36 |
| c5 perm_scale | 36/36 | 24/36 |
| c6 density | 25/36 | 27/36 |
| c8 contact_depth | 34/36 | 19/36 |
| c10 porosity_scale | 34/36 | 16/36 |
| c11 well_controls (probe) | 11/54 | 6/54 |
| c12 thickness_scale | 36/36 | 22/36 |
| c13 phase_declaration | 35/36 | 29/36 |
| two-fault | 30/36 | 24/36 |
| healthy kept | 98/100 | 33/100 |
| Handled correctly | 435/514 | 264/514 |

| General | Base | Re-SFT e2 | GRPO |
|---|---|---|---|
| Mean, thinking on | 89.1% | 87.5% | 88.2% |
| Mean, thinking off | 78.1% | 80.0% | 79.6% |

GRPO's suites with thinking on: IFEval 92.0%, MMLU-Pro 79.3%, GSM8K 93.6%, BFCL 88.0%; the largest drop from base is GSM8K's 2.0 points. With thinking off: 70.0%, 73.6%, 89.6%, 85.0%.

- **Checkpoint rule.** GRPO passes the general floor, loses the probe by 5 decks (6 against 11) and the fit by 171. **Epoch 2 stays the choice.** GRPO is a negative result and is not submitted.
- **Mechanism.** GRPO answers 67 of 100 healthy decks with a fault, and of its 183 failed faulty decks, 161 name a wrong class, 13 the right class with a fix that fails, and 9 call it healthy. Its groups taught that: of the failed answers in them, 463 call a faulty deck healthy and 57 flag a healthy deck, so the loss pushed down a "healthy" verdict about 8 times as often as a false alarm. 434 of the 484 groups are faulty decks, 2,560 of the passing answers name a fault and 339 keep a healthy deck. The model learned to name a fault, not to find the right one. A rerun would need the healthy groups weighted to balance the verdicts, and that is a new design and a new spend, so it waits for the participant.
- **Cost:** sampling about $1.95, training about $5.6, scoring 28 min on one H100 about $1.93: about $9.5 for GRPO.

## GRPO retry with balanced verdicts, Dec 7

The participant approved one retry: if it lost on val, epoch 2 would be locked the same day. It lost, so **epoch 2 (`lightning-lora-resft/checkpoint-326`) is locked.**

- **Verdict balance.** `src/grpo.py select-healthy` drew 640 more healthy train decks (`grpo/prompts_healthy.json`, none from the Dec 7 prompts), sampled 8 times by epoch 2 like the first run: 186 false alarms in 5,120 answers, and 149 groups with pass@8 from 1 to 7. `build-balanced` (manifest `deckfix/splits/grpo_balanced.json`) measures each side's z_norm advantage on the failed answers that misjudge health: false alarms on healthy decks 522.3, "healthy" on faulty decks 590.5. It drops random faulty groups carrying the second until the two match (25 dropped, 520.9). 608 groups: 199 healthy, 409 faulty.
- **Advantages.** `z_norm` in place of `quantile_norm`. With 0/1 rewards, quantile_norm gives a 7-of-8 group -1.53 on the failure and +0.157 on each pass, a net -0.43. Most Dec 7 groups were 6 or 7 of 8, so the update pushed the passing answers down too: their per-token log-prob fell from -0.037 to -0.049. z_norm sums to 0 in each group.
- **Hold near epoch 2.** `kl_beta: 0.05`, a k3 KL to the policy with every adapter disabled, which is epoch 2: Halo's offline GRPO scores that reference live under PEFT, with native expert LoRA beside it, and loads no second model. LR 1e-5, half the first run's. All-pass groups were left out: every advantage method gives a tied group 0, so they cannot anchor. The reward stays 1 or 0: credit for the right class with a failed fix would make "healthy" failures on faulty decks rank lower still, the side being balanced.
- **Training** (`grpo/grpo-lora-balanced.yaml`): 75 steps in 9.3 min on 8xH100. Passing answers held their log-prob (-0.0368 in steps 1-10, -0.0370 in steps 66-75) while failed answers fell (-0.024 to -0.043). Saved `lightning-grpo-balanced/checkpoint-75`.

### Result

| Class | Re-SFT e2 | GRPO | GRPO retry |
|---|---|---|---|
| c1 deck_structure | 36/36 | 31/36 | 35/36 |
| c3 pvt_shape | 31/36 | 14/36 | 25/36 |
| c4 unit_swap | 29/36 | 19/36 | 27/36 |
| c5 perm_scale | 36/36 | 24/36 | 33/36 |
| c6 density | 25/36 | 27/36 | 31/36 |
| c8 contact_depth | 34/36 | 19/36 | 29/36 |
| c10 porosity_scale | 34/36 | 16/36 | 30/36 |
| c11 well_controls (probe) | 11/54 | 6/54 | 10/54 |
| c12 thickness_scale | 36/36 | 22/36 | 34/36 |
| c13 phase_declaration | 35/36 | 29/36 | 33/36 |
| two-fault | 30/36 | 24/36 | 28/36 |
| healthy kept | 98/100 | 33/100 | 84/100 |
| Handled correctly | 435/514 | 264/514 | 399/514 |

| General | Base | Re-SFT e2 | GRPO retry |
|---|---|---|---|
| Mean, thinking on | 89.1% | 87.5% | 87.7% |
| Mean, thinking off | 78.1% | 80.0% | 80.2% |

The retry's suites with thinking on: IFEval 91.0%, MMLU-Pro 78.2%, GSM8K 93.6%, BFCL 88.0%; the largest drop from base is GSM8K's 2.0 points. With thinking off: 70.7%, 72.1%, 92.4%, 85.5%.

- **Checkpoint rule.** The retry passes the general floor and is within 3 decks of epoch 2 on the probe (10 against 11), so the fit decides: 399 against 435. Epoch 2 stays.
- **What moved.** The retry is the better GRPO by 135 decks. It fixes 6 more c6 decks than epoch 2, the class the groups weighted most, and calls 29 faulty decks healthy where epoch 2 calls 50. It pays for that with 16 false alarms (epoch 2: 2) and 57 faulty decks named as the wrong class (epoch 2: 22). Balancing the verdicts cut the shift toward naming a fault but did not remove it, and c3, c8 and c10, with 12 to 17 groups each, lost 4 to 6 decks.
- **Cost:** sampling about $1.70, training about $6.9, scoring 27 min on one H100 about $1.91: about $10.5 for the retry.

## Final eval: re-SFT epoch 2 on test and hard, Dec 7

The locked checkpoint (`lightning-lora-resft/checkpoint-326`, chosen on val) asked all 160 frozen test and hard decks in both modes through `modal_eval.sh`, one H100, 64 in flight, seed 0, the prompt and sampling of every earlier column. Results: `deckfix/results/eval_test+hard_vllm-lightning-resft-e2{-nothink,}@0.{json,md}`; every column is in `deckfix/results/comparison_test+hard.md`.

| Fixed, or kept healthy | Base, thinking 16k | Base, no-think | SFT e2, no-think | **Re-SFT e2, no-think** | Re-SFT e2, thinking 16k | Qwen3.6-35B-A3B | GPT-OSS-120B | Gemini 3.8 Flash |
|---|---|---|---|---|---|---|---|---|
| Test c1 | 3/12 | 2/12 | 12/12 | 12/12 | 8/12 | 6/12 | 7/12 | 12/12 |
| Test c2 (held out) | 9/12 | 0/12 | 0/12 | 0/12 | 4/12 | 9/12 | 10/12 | 12/12 |
| Test c3 | 1/12 | 0/12 | 12/12 | 9/12 | 3/12 | 5/12 | 6/12 | 12/12 |
| Test c4 | 0/12 | 0/12 | 12/12 | 10/12 | 10/12 | 2/12 | 2/12 | 12/12 |
| Test c5 | 7/12 | 0/12 | 12/12 | 12/12 | 9/12 | 12/12 | 10/12 | 12/12 |
| Test c6 | 0/12 | 0/12 | 10/12 | 8/12 | 8/12 | 2/12 | 3/12 | 12/12 |
| Test c7 (held out) | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 1/12 | 12/12 |
| Test c8 | 1/12 | 0/12 | 12/12 | 12/12 | 4/12 | 4/12 | 3/12 | 12/12 |
| Test healthy kept | 3/24 | 0/24 | 24/24 | 21/24 | 6/24 | 0/24 | 1/24 | 24/24 |
| Hard two-fault | 0/8 | 0/8 | 1/8 | 4/8 | 4/8 | 0/8 | 1/8 | 7/8 |
| Hard contact one layer off | 0/8 | 0/8 | 5/8 | 4/8 | 1/8 | 0/8 | 0/8 | 8/8 |
| Hard unit slip | 0/8 | 0/8 | 0/8 | 0/8 | 2/8 | 0/8 | 0/8 | 7/8 |
| Hard water endpoint | 1/8 | 0/8 | 0/8 | 0/8 | 2/8 | 1/8 | 2/8 | 8/8 |
| Hard healthy kept | 1/8 | 0/8 | 8/8 | 8/8 | 1/8 | 0/8 | 0/8 | 8/8 |
| **Handled correctly** | 26/160 | 2/160 | 108/160 | **100/160** | 62/160 | 41/160 | 46/160 | 158/160 |

- **The submission** handles 100 of 160 with thinking off, against base's 2 (26 with thinking) and the two open-weight baselines' 41 and 46. Gemini 3.8 Flash handles 158. With thinking on it handles 62: 16 answers are unparseable, 5 reach the token cap, and 25 of 32 healthy decks are flagged.
- **It is 8 below SFT epoch 2** (108), the Dec 2 checkpoint the re-SFT replaced. On test it loses 3 c3, 2 c4 and 2 c6 decks and 3 healthy decks. Val showed the same trade before the choice: on c3, c4 and c6 the re-SFT scored 31, 29 and 25 of 36 against SFT epoch 2's 33, 36 and 32. Val's total went the other way (435 against 309) because val carries the new classes c10, c12, c13 and two-fault decks, which test does not; of those, hard holds only two-fault decks, where the re-SFT fixes 4 of 8 against 1. With one seed on 160 decks, sampling noise may account for part of a gap of 8, but the class pattern matches val's.
- **Held-out classes stay at 0** with thinking off: c2, c7, the unit slip and the water endpoint, as for SFT epoch 2. Thinking on fixes 4 c2 decks and 2 each of the unit slip and the water endpoint, and loses most of the trained classes and the healthy decks.
- **The choice stands.** Checkpoints are chosen on val only (Dec 2), so test cannot move it back to SFT epoch 2 without tuning on test. Both results are reported. The participant confirmed it after reading both on Dec 8: "Keep re-SFT epoch 2".
- **Cost:** 24.9 min on one H100, about $1.72.

## Organizer FAQ, Dec 5

From the organizers' Discord FAQ (last updated Dec 5) and their Dec 3 announcement, as relayed by the parent session:

- **Deadline:** Dec 13, 11:59 PM Pacific (Dec 14, 1:59 AM Central). Pushes to GitHub or HF after that do not count. The branch is judged as it stands at the deadline, and pushing after `final_review: true` is fine until then.
- **Eval time limit:** 2 hours on vLLM for one run of our eval on our model with one seed, grading included. The base-model run and engine start-up do not count. Everything else except training must fit in 30 minutes. They run our vLLM launch line and eval command as written, and we define the URL form, API key and chat template. The server runs in a separate vLLM image; the eval may serve from an upstream vLLM image pinned by digest (an exception to the 1.3.0 rule). A Modal sandbox may use its own image if the repo defines it with pinned packages. Our thinking-off eval on test and hard is about 0.2M output tokens, minutes. A thinking-on run of the same 160 cases was 2.65M tokens, about 20 min at the rates above.
- **Manifest:** `run.command` is the fine-tuning run and `finetune.eval_command` the eval, run on the base model and on our checkpoint. Both run from the submission branch, so they may call scripts not in `base_commit`; our commits must sit on top of `base_commit` in one history. The GitHub App must be installed on the repos (it is on halo and halo-private; check the public fork when it exists).
- **Partner prizes** are judged from a "Platforms used" section of the write-up, `partner_tracks` and section 6 of the manifest: what ran on each platform and how much (hours, tokens, spend), with links to the code that calls it. Modal ran all training, serving and grading, so the ledger's Modal rows feed that section, and the OpenRouter and OpenAI rows too.
- **Write-up:** no weighted rubric; results and how to reproduce them matter most. Text generated in one go costs points. HF Space or Lovable only.
- **Trajectories** may be cleaned of secrets, personal data and unrelated sessions, but what remains must not be rewritten. Missing trajectories cost only "Best projects overall", which also weighs public reception (the X post).
- One repeat per side is enough for benchmark rows (optimization tracks, not ours).

### Submission checklist (organizers' "How to submit", Participant Guide and Discord FAQ, read Dec 5 and Dec 7)

- **Dates.** Deadline Dec 13, 11:59 PM Pacific; judging and reruns Dec 14-20, when the organizers may contact participants; winners Dec 21.
- **Final submission.** `final_review: true`, with `competition/submission.yaml` and `competition/SUBMISSION.md` filled in. The final code is pushed to the public fork, matching the private repo, with the GitHub App on both.
- **Write-up** on an HF Space or Lovable, readable without sign-in, naming the team lead and carrying a "Platforms used" section.
- **X post**, required on post-training tracks; its link goes in `finetune.post`. The participant posts it.
- **HF model and datasets** public, each card saying it is for the Halo competition and trained with Halo.
- **Trajectories** are optional for this track and count only for Best projects overall. Secrets and personal data come out; the rest stays unedited. Claude Code sessions are under `~/.claude/projects`.
- **Eval serving.** Judges run our launch line, and loading a LoRA by its Hub ID is allowed. Whether an adapter could replace the 59 GiB folded upload is unchecked: ours targets Mamba `in_proj`/`out_proj` and the expert projections, which vLLM's LoRA path for Nemotron-H would have to serve, and Halo folds expert LoRA on save. Check before the HF upload.
- **Best use of White Circle:** a single-turn generator scored by White Circle in offline GRPO would qualify. Not in our plan; no spend.

## Organizer re-run, Dec 3

From the FAQ:
- The organizers run `eval_command` as written, swapping the model and the seed, on the base model and on ours, 3 seeds each.
- They prefer a vLLM endpoint on Halo's 1.3.0 vLLM image, patched at start, not rebuilt.
- The eval may download and pin-install software. It has 2 hours on vLLM, and everything but training and eval has 30 minutes.
- They retrain the top 5 from `run.command`, from public data on HF.

The manifest's section 2 still says the rerun installs nothing. The FAQ is newer and allows installs for the eval. Our training path installs nothing unless `--rebuild` is asked for.

### Eval command (`deckfix/eval/eval.sh`)

```bash
bash deckfix/eval/eval.sh --model nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16 --seed 0
```

- **Arguments.** `--model` is a hub id or a local path, and `--seed` an integer: the two the organizers swap. `--thinking both|on|off` defaults to both. `--out` defaults to `/tmp/deckfix-eval`, outside the repository.
- **Where it runs.** On `public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0` as root, on one GPU.
- **What it does.**
  1. Installs OPM Flow (below).
  2. Starts `vllm serve` with the Nemotron-H flags we serve with on Modal: release tokenizer, `--moe-backend triton`, `--reasoning-parser nemotron_v3`, `--mamba-ssm-cache-dtype float32`, 40,960-token context, 64 sequences. If `VLLM_SERVER_URL` is set, it uses that server instead.
  3. Asks the 160 frozen test and hard decks in each mode, 64 in flight, and grades every answer with OPM Flow.
  4. Prints one JSON line per mode, then `{"model", "seed", "minutes", "scores": {"thinking_on", "thinking_off"}}`.
- **The score.** Decks handled correctly: a faulty deck fixed or a healthy deck kept, over all 160. `pilot.py summary` reproduces the reported tables from the cached results:

| Model | Thinking on | Thinking off |
|---|---|---|
| Base Lightning | 26/160 (0.163) | 2/160 (0.013) |
| SFT epoch 2 | not run | 108/160 (0.675); 108/160 again graded inside the vLLM image |
| Re-SFT epoch 2 (the submission) | 62/160 (0.388) | 100/160 (0.625) |

- **Tested offline.** A fake server stood in for vLLM and the PPA install was skipped, as OPM was already installed: 68 s for 2 × 160 decks, all graded.
- **Time on one H100.**
  - Base in both modes: about 33 min of asking and grading (Dec 2's two runs together).
  - SFT thinking off: about 4 min. Its thinking-on time is unknown, at most about base's.
  - Setup: OPM about 2-6 min, the 60 GB download a few minutes, vLLM ready in 182-221 s on Modal.
  - A run is under an hour, against the 2-hour limit.
- **Seeds.** `--seed S` makes the route `vllm-deckfix@S`.
  - Each request's `seed` is the first 31 bits of sha256("S:<case id>"). vLLM samples that request with its own generator at temperature 1.0 and top_p 0.95.
  - So a seed fixes every deck's stream, and three seeds give three independent samples of each deck.
  - A rerun with the same seed draws the same streams but is not bit-identical: batch composition moves bf16 logits and MoE routing.
  - The offline run checked that seeds repeat for a seed and change with it.
  - Checked on Modal, Dec 4: SFT epoch 2 asked 16 val decks twice with seed 0, thinking off, once with 16 in flight and once with 64. 10 answers came back identical; at temperature 1.0 that happens only if the per-request seed is honoured. The other 6 match for 15 to 525 characters, then drift, as bf16 batch effects predict; 5 of the 6 keep the same fault class.
- **Hardware.** `run.hardware` is H100, where every number was measured; it covers our eval too.

### Pinned OPM Flow in the 1.3.0 images

- **OS.** Both `halo:vllm-0.32.0-1.3.0` and `halo:hopper-1.3.0` are Ubuntu 24.04 (noble), amd64, Python 3.12. That comes from their registry config on ECR Public, read with an anonymous token, no pull.
- **Source.** OPM's Launchpad PPA publishes `libopm-simulators-bin 2026.10-1~noble`, the version every grade so far used. The PPA removes a release a day or so after the next one lands (2026.04 went on Nov 26). 2026.10 should stay through judging, until 2027.04 is out.
- **`deckfix/eval/install_opm.sh`.**
  - Adds the PPA with its public signing key committed beside the script (`opm-ppa.asc`, fingerprint 91121C48 A10BAC66 1586B42A 50BDC274 73618B59, matching Launchpad). No keyserver at run time.
  - Pins every `libopm-*` package to `2026.10-1~noble` and installs without recommends.
  - pip-installs the `opm` Python package 2026.10 and its three pure-Python dependencies by sha256, with `--no-deps`, into `/opt/deckfix_deps`, so vLLM's packages stay as they are.
  - It refuses any OS but noble and skips what is already installed.
- **Size and time, estimated.** apt resolves the closure to at most 307 packages, about 990 MB to download and 6.8 GB installed, counting everything; the image already has much of it. At typical mirror speeds that is about 2-6 min.
- **Tested in the image, Dec 4** (`deckfix/eval/check_image_modal.py`, a Modal CPU container from `halo:vllm-0.32.0-1.3.0`, as root):
  - The first try failed: apt reported held broken packages. The image ships rdma-core 60.0 (`libibverbs1`, `ibverbs-providers`) with no `-dev` package. OPM's DUNE dependency reaches Ubuntu's `libibverbs-dev` 50.0 through `libopenmpi-dev`, and that one demands the 50.0 runtime.
  - Fix in `install_opm.sh`: when the installed `libibverbs1` has no matching `-dev` candidate, it installs a placeholder `libibverbs-dev` at the installed version, built with `dpkg-deb`. OPM Flow never reads those headers. The image's RDMA runtime stays at 60.0 and `ldconfig` still resolves `libibverbs.so.1` to it. On a stock noble the real package installs as before.
  - With the fix the install took 21 s on 8 CPUs (43 s on 4). `flow --version` prints 2026.10 as root, with no MPI complaint. The opm wheel imports with the image's numpy 2.2.6.
  - Grading SFT epoch 2's 160 cached test and hard answers inside the image gave 108/160, the same as on the dev host, in 29 s.
- **Fallback.** If the PPA drops 2026.10, mirror the exact `.deb` files to an HF dataset beside the source link (GPL-3.0) and install those by hash.

### Reproduce command (`deckfix/train.sh`)

```bash
bash deckfix/train.sh                # run.command; run.config deckfix/sft/resft-lora.yaml, 8 GPUs, H100
```

- **Where it runs.** Halo's `hopper-1.3.0` image, from the repository root, on one 8-GPU node.
- **Data.** By default it downloads `sft/rationale/train+replay.jsonl` (7,060 rows: deck and replay rows, mixed) from the published dataset at a pinned revision. It stops unless the sha256 matches `deckfix/splits/sft.json`.
- **Training.** It writes the config with the data and output paths under `--out` (default `$HALO_DATA_ROOT/deckfix-train`, outside the repository), then runs `torchrun --nproc_per_node=8 scripts/training/sft.py`.
  - The recipe uses only Halo's own script and config keys.
  - About 25 min on 8×H100.
- **`--rebuild`.**
  - Regenerates the cases instead: OPM install, `dataset.py rebuild train`, `sft.py rebuild train`.
  - Both new commands compare with the committed manifests instead of writing them, and stop on any difference.
  - Then it downloads `sft/replay.jsonl` by hash and mixes it with the rebuilt deck rows (`replay.py mix`), which must give the manifest's hash for `rationale/train+replay`. Tested locally: `build` then `mix` leave the manifest unchanged.
- **Rebuild timing.** A from-scratch rebuild into a fresh folder, 22 workers on 24 vCPUs: val (663 seeds) took about 2 min and train (7,558 seeds) about 23 min, 1,483 s together; `sft.py rebuild train` then took 5 s. Every case file and both SFT train files match the committed manifests byte for byte. Train alone, about 23 min, is too close to the 30 minutes with the model download beside it. So the default is the HF download, and `--rebuild` is the proof that the data is reproducible.
- **Replay rows.** They cannot be rebuilt bit for bit (sampled on OpenRouter), so they always come from the dataset, checked by hash.
- **Manifest fields.**
  - `finetune.command` is the launch line the run used. On Modal that is `sft_modal.py::train`, which runs the same torchrun line in the same image.
  - `run.minutes` gets filled from the re-SFT's log.

### What has to be on HF

| What | Contents | Still to write |
|---|---|---|
| Dataset, `<participant>/deckfix` (public before the Dec 13 deadline) | SFT rows (`rationale/` and `plain/` train and val), replay rows with their sources, the case files of train and val, the manifests | Dataset card: White Circle Halo Competition; generator and OPM self-check; seed ranges and the overlap audit; replay sources and licences; generated with `openrouter: nvidia/nemotron-3.5-lightning` (base self-distillation, no frontier outputs); the OPM/opm-tests SPE1 licence for the derived decks, to check |
| Model, `<participant>/...` | The chosen folded checkpoint (63 GB safetensors), the release tokenizer and chat template | Model card: competition, base model and its licence, recipe, val, test and hard results, general-check results, limits |
| Eval data | The frozen test and hard cases are committed in `deckfix/data/` (5.5 MB); `eval_data` can name that path | A mirror on HF is optional |
| Trajectories | Session logs, scanned and compressed | Over 10 MB goes to HF |
| Writeup | HF Space or Lovable | All of it |

`train.sh` takes the dataset id and revision once the dataset is published. Uploads are the participant's: they sign in to HF themselves.

## LoRA SFT smoke on Modal, Dec 2

The whole SFT path runs on Modal: train, save, serve, grade. `deckfix/sft_modal.py` runs Halo's `nemotron-3.5-lightning-ep8-lora.yaml` recipe (`deckfix/sft/smoke-lora.yaml`, smoke changes marked) on one 8xH100 node, on Halo's `hopper-1.3.0` image with this branch's `halo/` and `scripts/` in place of the image's copy (`uv.lock` is unchanged since 1.3.0).

- **Feasibility.** A 1-H100 doctor: x86_64, driver 620.70 (R580+ needed), SM90, torch 2.11 with CUDA 13; DeepEP, FA2, FA3, causal-conv1d and the merged `halo` import. Modal gave an 8xH100 node with no wait. `nvidia-smi topo -m` cannot run in Modal's sandbox, and NCCL's EFA plugin warns that it has no RDMA network, which one node does not use. A CPU check parses the YAML and imports the training script before any GPU starts; it would have caught the first launch's failure (Modal's protobuf on `PYTHONPATH` broke wandb's import), which Halo's processes now run without.
- **Data.** 300 rows drawn from `sft/rationale/train.jsonl` (`sft.py subset 300`), rendered with Lightning's own template. Every row extends the thinking-off generation prompt (`<|im_start|>assistant\n<think></think>`), so the loss covers `<think></think>`, the JSON and `<|im_end|>`, and nothing before it. Whole rows: median 2,802 tokens, p95 2,990, max 3,299 on the subset; median 2,797, p95 2,996, max 4,491 over all 3,998 train rows, against the recipe's 16,384. The trained part has a median of 250 tokens and a maximum of 641.
- **Run.** ep8, LoRA r=32 on attention, Mamba and expert projections, packing at 16,384, 8 packed rows a step, 14 steps (two epochs), cosine LR from 1e-4 after 2 warmup steps, FA3. Loss by step: 1.356, 1.627, 1.567, 1.189, 0.984, 0.869, 0.758, 0.769, 0.643, 0.690, 0.629, 0.569, 0.544, 0.614 (token accuracy 0.77 to 0.86). 2.6 s a step, 5,775 tokens/s per rank; rank 0 peaked at 33.1 GiB allocated and 45.7 GiB reserved. The model loaded in about 3 minutes from the `deckfix-hf-cache` volume.
- **Save.** One folded save (`merge_expert_lora_on_save`) to the `deckfix-ckpt` volume: 6,243 tensors, 63.2 GB streamed in about 80 s, plus the resume adapter. It never touches git.
- **Serve.** `serve_modal.py` with `DECKFIX_SERVE_CKPT=lightning-lora-smoke/checkpoint-14` served it on one H100, healthy after 221 s. `pilot.py eval vllm-lightning-smoke-nothink --ids ...` asked 3 cases with thinking off. They were test cases, which breaks the val-only rule above; nothing was trained or chosen on them, and the three answers are a smoke, not a result, left out of every reported table. All three answers open with the `"rationale"` key, so the training reached the served weights. None is a real result: the healthy deck scores valid only because its JSON did not parse (an unparseable answer edits nothing), and the two faulty decks were called healthy. On `c1_slash`, a repair case whose run stopped with exit status 1, the answer was well-formed JSON with the rationale first, but it said the deck runs all 1,800 days and is healthy. On `c5_perm_div1000` it nested its verdict under an `"output"` key.
- **Cost.** About 6 min of 8xH100 for the run and 4 min of one H100 for serving: about $4-5 with the failed launch and the doctor (ledger). Modal's billing page has the exact figure.

Full SFT on about 4,000 rows at the measured rate: 11.2M tokens an epoch at 46,000 tokens/s across the node is about 4 minutes of training an epoch. With 3 minutes of load, 1.5 of save and 1-2 of start, one epoch is about 10 minutes (about $6) and three epochs about 18 minutes (about $10), plus serving for the eval.

Harness gap seen here: an unparseable answer on a healthy deck counted as no false alarm, since it edits nothing. Fixed the same day ([Healthy-deck rule](#healthy-deck-rule-dec-2)).

## Upstream merge, Dec 2

`work` merged the `competition` branch of the `halo` remote at `db5cca3f2` (19 commits since `e4048dd7`) with no conflicts. `base_commit` moved to `db5cca3f2f529557a50dc9c76d116469dfbbdb32`, as AGENTS.md asks after every merge of the tip. The merge touched nothing in `deckfix/`; `pilot.py check` still passes 33/33, and the frozen test and hard splits still verify with the same hashes.

What it means for the Lightning plan:
- The H100/H200 backward fix runs fla's gated delta-rule backward (`chunk_bwd_dqkwg`) in PyTorch where Triton 3.6 miscompiles it. That kernel serves Qwen3.5, Qwen3.6, Qwen3-Next, Qwen3.8-Flash-Next and Ring. Lightning's Mamba-2 layers run on Halo's own scan, so the fix does not touch our SFT or GRPO on Modal H100s.
- A lazy EP, PP or MTP-head load now compares the bytes its plan puts on each GPU with that GPU's memory, and stops before loading any weight when they don't fit. An over-large Lightning layout on an 80 GB H100 now fails at load instead of mid-load.
- The collator's new segment handling is opt-in per family (Muse Glimmer, Inkling); our rows are plain JSON answers and are unchanged.
- The reference-benchmark fairness checks apply to optimization tracks; `ft-nemotron` is measured by our own eval.
- Muse Glimmer, Muse Spark and the setup-script fixes do not apply.

## Next step

- **Dec 3 baselines: done on Dec 2.** Gemini Flash, Qwen3.6-35B-A3B and GPT-OSS-120B ran on test and hard, and gpt-6.2-astra on hard (sections above). Hosted spend: OpenRouter $4.654, OpenAI $0.879.
- **SFT: done on Dec 2** ([Full LoRA SFT](#full-lora-sft-dec-2)). Epoch 2 (`lightning-lora-full/checkpoint-186`) leads on val; on test it fixes 70/96 with no false alarms, but none of the held-out classes ([SFT epoch 2 on test and hard](#sft-epoch-2-on-test-and-hard-dec-2)). The `plain` variant is an ablation, run only if GPU budget is left after GRPO.
- **Re-SFT data: built on Dec 2** ([Re-SFT data build](#re-sft-data-build-dec-2)). The 2-epoch re-SFT, the epoch 2 val baseline, the val scoring and GRPO all wait for the participant to confirm the $200 Modal credit. Without it, the one-epoch fallback config is ready.
- **General guard and organizer re-run: built on Dec 3, offline** ([General-skills guard](#general-skills-guard-dec-3), [Organizer re-run](#organizer-re-run-dec-3)).
- **Dec 4: checks run, replay rows built** ([Dec 4](#general-check-replay-rows-and-the-epoch-2-val-baseline-dec-4)). The OPM install works in the vLLM image after a fix. Epoch 2 passes the general floor. Its val baseline is 0/54 on the probe and 0 to 1 of 36 on each new class. The re-SFT on the 7,060 rows ran from 02:18:07 CST.
- **Re-SFT scored, epoch 2 chosen** ([Re-SFT and the checkpoint choice](#re-sft-and-the-checkpoint-choice-dec-4)). `lightning-lora-resft/checkpoint-326` handles 424/514 val decks (SFT epoch 2: 309), passes the general floor, and fixes no probe deck.
- **Dec 5: thinking on fixes no probe deck either** ([Thinking on](#thinking-on-on-the-probe-dec-5)). Recommended: GRPO and the eval's headline mode with thinking off. The deadline is Dec 13, 11:59 PM Pacific ([Organizer FAQ](#organizer-faq-dec-5)). Next: GRPO waits for the participant. Still open: the HF dataset and model repos, and the final eval on test and hard.
- **Dec 5: probe brief fixed** ([Probe brief fix](#probe-brief-fix-dec-5)). Epoch 2 now fixes 11/54 probe decks with thinking off. GRPO is prepared but not run: `src/grpo.py` picked 960 train prompts (`grpo/prompts.json`), `grpo/grpo-lora.yaml` is the config (LoRA on epoch 2, no KL, no replay), and `sft_modal.py` runs it with `DECKFIX_TRAIN_SCRIPT`. The config is not yet checked on Modal. The participant approved GRPO through the parent session; the launch waits for a direct go-ahead in the working session, with the PC on for about 2 hours (sampling 35-45 min, local OPM grading, training 20-30 min, scoring about 25 min). Never edit a file under `deckfix/` while `modal serve` runs: it reloads the server.
- **Dec 7: GRPO run, epoch 2 kept** ([Offline GRPO](#offline-grpo-dec-7)). GRPO handles 264/514 val decks against epoch 2's 435 and flags 67 of 100 healthy decks; it passes the general floor. Epoch 2 (`lightning-lora-resft/checkpoint-326`) is the submission. Modal total about $32.0 of the $208.42. Next, waiting for the participant: the final eval on test and hard, then the HF repos and the write-up. A GRPO rerun with balanced verdicts is possible but not planned.
- **Dec 7: GRPO retry run, epoch 2 locked** ([GRPO retry](#grpo-retry-with-balanced-verdicts-dec-7)). Balanced verdicts, z_norm and a KL to epoch 2 bring GRPO to 399/514 val decks (epoch 2: 435), 10/54 on the probe (11), and 84/100 healthy kept (98). It passes the general floor. Epoch 2 (`lightning-lora-resft/checkpoint-326`) is the submission. Modal total about $42.5 of the $208.42. Next, waiting for the participant: the final eval on test and hard.
- **Dec 7: final eval run** ([Final eval](#final-eval-re-sft-epoch-2-on-test-and-hard-dec-7)). Re-SFT epoch 2 handles 100/160 test and hard decks with thinking off (SFT epoch 2: 108, base 2, Gemini 3.8 Flash 158) and 62/160 with thinking on. Held-out classes stay at 0 with thinking off. Modal total about $44.2. Next: the HF repos, the LoRA-by-Hub-ID check, the write-up and the submission checklist (Dec 11-12).
- **Dec 8: submission drafted.** The cutoff is Dec 13, 11:59 PM PT (Dec 14, 7:59 AM UTC), per the `competition` branch's README of Dec 6; this checkout's AGENTS.md and README still say Dec 10 CET, from before that change. The branch moved to Halo 1.3.1 on Dec 9 00:22 UTC; we do not merge it: a submission is rerun in the image of its `base_commit`'s release, 1.3.0 for ours, where every result here was measured. `submission.yaml` and `SUBMISSION.md` are filled except the HF ids, `partner_tracks`, the branch, `writeup`, `finetune.post` and `trajectories`; `result.repeats` is 1 of the 3 the manifest asks for. Drafts: `competition/hf-model-card.md`, `competition/hf-dataset-card.md`, `competition/writeup-facts.md`. The model upload is the folded checkpoint, served as it was measured; the adapter path stays unchecked. Waiting for the participant: seeds 1 and 2 of the final eval, the HF account and sign-in, the public fork, partner tracks, the write-up and the X post.
- **Dec 8: organizer answers on the eval** (Discord, relayed by the parent session). The eval command must only evaluate, runs as written in the image it names with no extra capabilities, and is not tried by the organizers before the cutoff; network access in their container was not addressed. `SUBMISSION.md` and the manifest's notes now say that `eval.sh` trains nothing, that installing OPM and serving vLLM are its grading setup, and that it needs Launchpad, the Ubuntu archive, PyPI and HuggingFace. Vendoring OPM's packages would not remove the network need (the model downloads from HF) and is over the 10 MB file limit, so it is not done. The organizers aim to retrain the top 10 from scratch with `train.sh`.
- **Dec 8: eval seeds 1 and 2, thinking off** (approved: "Yes, go ahead"). One H100 each on Modal, test and hard, 160 decks:

| Model | Seed 0 | Seed 1 | Seed 2 | Mean | Test mean | Hard mean |
|---|---|---|---|---|---|---|
| Base Lightning | 2 | 3 | 6 | 0.0229 | 0.0306 | 0.0 |
| Re-SFT epoch 2 | 100 | 107 | 100 | 0.6396 | 0.7194 | 0.4 |

  - The manifest's headline is now the three-seed mean with `repeats: 3`; the thinking-on point stays seed 0.
  - Held-out classes: 1 of 120 decks fixed across the three seeds (hard `krw_endpoint`, seed 1). Trained classes on test: 9 to 12 of 12 on seeds 1 and 2.
  - SFT epoch 2 (Dec 2) handled 108 at seed 0, its only seed; this model handles 100 to 107 over three.
- **Dec 8: HF ids.** The participant chose their personal account, `awojinrin` (read from its settings page in Chrome). Model `awojinrin/Nemotron-3.5-Lightning-30B-A3B-deckfix`, dataset `awojinrin/deckfix`; the manifest, both cards and `train.sh` carry them, and `train.sh` now refuses to fetch until `HF_REVISION` is set too. `deckfix/hub_modal.py` uploads from a Modal CPU container with the token from the Modal secret `huggingface`, both repos private: `python hub_modal.py` lists 147 MB of SFT rows, 6,000 + 514 case files and the manifests for the dataset, and 19 files, 63.2 GB, for the model. Nothing is created or uploaded yet: that waits for the participant's write token in that secret and their go-ahead.
- **Dec 8: both repos on the Hub, private** (approved: "Yes, token is in"). Dataset `awojinrin/deckfix` at `590f2756`, 334 MB, uploaded 20:51-20:54 CST; `sft/rationale/train+replay.jsonl` there carries the sha256 in `splits/sft.json`, and `train.sh` pins that revision. Model `awojinrin/Nemotron-3.5-Lightning-30B-A3B-deckfix`, uploaded 20:54-20:57 CST (Xet deduplicates against chunks the Hub already holds): the first pattern `*.safetensors` also matched `resume_adapter/adapter_model.safetensors` (1.7 GB of resume state), so `model-*-of-*.safetensors` replaces it and `hub_modal.py::prune` removed the stray file. The repo is now the 13 shards, the index, configs, tokenizer, chat template and card: 21 files, 63.17 GB, at `0421b6df`. Modal CPU time for the three runs: cents.
- **Dec 8: `eval.sh` end to end, as the judges run it** (approved: "Yes, both modes"). `deckfix/eval_modal.py` unpacks `git archive HEAD` in `halo:vllm-0.32.0-1.3.0` on one H100 as root, with no HF cache, and runs `bash deckfix/eval/eval.sh --model awojinrin/Nemotron-3.5-Lightning-30B-A3B-deckfix --seed 0` (HF_TOKEN only because the repo is still private). A first launch asked for a 200 GiB disk, under Modal's 512 GiB minimum, and stopped before a container started.
  - OPM installed from the PPA in 35 s; vLLM served the model, downloaded by its hub id, after 472 s; both modes finished in 29.5 min.
  - Scores: thinking off 0.6937 (111/160: test 67/96 fixed with 1 false alarm, hard 13/32 fixed), thinking on 0.45 (72/160). Settings match the Dec 7 and Dec 8 runs except the served name; 38 thinking-off answers are word for word those of seed 0's, and the rest drift with batch composition. So it is a fourth thinking-off sample (100, 107, 100, 111; mean 104.5) and a second thinking-on one (62, 72). The manifest keeps the three-seed headline. Results in `deckfix/results/e2e/`.
- **Dec 8: public.** Partner tracks `modal` and `openrouter` (the participant: "Sure"). The branch `work` is on the public fork `awojinrin/halo` (public, a direct fork of `whitecircle/halo`), after a scan of the 56 commits since `base_commit` for key-shaped strings, secret file names and files over 10 MB found none. The Halo Competition App is installed on both `awojinrin/halo` and `awojinrin/halo-private` under "Only select repositories". The participant made both HF repos public; without credentials the dataset's `train+replay.jsonl` at `590f2756` downloads with the manifest's sha256, and the Hub reports both repos neither private nor gated. Left for the participant: the write-up, the X post, `writeup`, `finetune.post`, `trajectories` and `final_review`.
