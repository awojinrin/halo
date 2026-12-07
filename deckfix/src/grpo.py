"""Offline GRPO rows from the policy's own samples on train decks, graded by OPM.

  python grpo.py select            pick the train prompts (weighted toward the weak classes); writes ../grpo/prompts.json
  python grpo.py build             8 graded samples a prompt -> DECKFIX_DATA/grpo/train.jsonl, prompts with pass@8 in 1..7
                                   only; records counts and the sha256 in ../splits/grpo.json
  python grpo.py select-healthy    healthy train decks not in prompts.json; writes ../grpo/prompts_healthy.json
  python grpo.py build-balanced    both prompt sets -> DECKFIX_DATA/grpo/train_balanced.jsonl, trimmed so false alarms
                                   and "healthy" answers on faulty decks carry equal z_norm advantage; ../splits/grpo_balanced.json

Sampling and grading are `pilot.py eval vllm-<policy>-nothink@0 ... @7 --split train --ids <prompts>` with
DECKFIX_RESULTS=GRPO_RESULTS, or GRPO_HEALTHY_RESULTS for prompts_healthy.json, since a run's results file holds only
the ids it was given. Train decks only: val, test and hard never reach a GRPO row.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
from collections import Counter
from pathlib import Path

import dataset as D
import llm

HERE = Path(__file__).resolve().parent
PROMPTS = HERE.parent / "grpo" / "prompts.json"
PROMPTS_HEALTHY = HERE.parent / "grpo" / "prompts_healthy.json"
MANIFEST = D.SPLITS_DIR / "grpo.json"
MANIFEST_BALANCED = D.SPLITS_DIR / "grpo_balanced.json"
OUT = D.DATA / "grpo" / "train.jsonl"
OUT_BALANCED = D.DATA / "grpo" / "train_balanced.jsonl"
GRPO_RESULTS = Path(os.environ.get("DECKFIX_GRPO_RESULTS", Path.home() / "deckfix-grpo"))
GRPO_HEALTHY_RESULTS = Path(os.environ.get("DECKFIX_GRPO_HEALTHY_RESULTS", Path.home() / "deckfix-grpo-healthy"))
POLICY = "vllm-lightning-resft-e2-nothink"
SAMPLES = 8
SEED = 0
# prompts per train group: the classes re-SFT epoch 2 misses on val (c6 25/36, c4 29/36, two-fault 30/36) get the
# most; every other trained class and healthy decks keep a share, so a gain there cannot come from new false alarms
PER_GROUP = {"c6": 160, "c4": 160, "two_fault": 200, "healthy": 160,
             "c1": 40, "c3": 40, "c5": 40, "c8": 40, "c10": 40, "c12": 40, "c13": 40}
# the Dec 7 groups pushed a "healthy" verdict down 4.5 times harder than a false alarm (z_norm mass 590 against 131);
# epoch 2 false-alarms on about 5% of healthy samples, so about 640 more healthy decks bring the two near level
EXTRA_HEALTHY = 640


def cmd_select() -> None:
    m = json.loads((D.SPLITS_DIR / "train.json").read_text())
    by = {}
    for e in m["entries"]:
        by.setdefault(e["group"], []).append(e["id"])
    assert set(PER_GROUP) == set(by), f"train groups {sorted(by)} differ from PER_GROUP"
    rng = random.Random(SEED)
    ids = sorted(i for g, n in PER_GROUP.items() for i in rng.sample(sorted(by[g]), n))
    PROMPTS.parent.mkdir(exist_ok=True)
    PROMPTS.write_text(json.dumps(dict(split="train", train_sha256=m["split_sha256"], seed=SEED, per_group=PER_GROUP,
                                       ids=ids), indent=1) + "\n")
    print(f"{len(ids)} train prompts -> {PROMPTS}")


def _train_cases() -> dict:
    return {json.loads(p.read_bytes())["id"]: json.loads(p.read_bytes()) for p in (D.DATA / "train").glob("*.json")}


def _groups(prompts: Path, results: Path, cases: dict) -> tuple[list[tuple[dict, list[dict]]], Counter]:
    """(case, its 8 graded answers) for each prompt with pass@8 in 1..7, and the pass@8 counts over all prompts."""
    sel = json.loads(prompts.read_text())
    answers = {}
    for k in range(SAMPLES):
        path = results / f"eval_train_{POLICY}@{k}.json"
        answers[k] = {r["id"]: r for r in json.loads(path.read_text())}
    kept, passes = [], Counter()
    for cid in sel["ids"]:
        rs = [answers[k].get(cid) for k in range(SAMPLES)]
        if any(r is None or r["api_error"] for r in rs):
            raise SystemExit(f"{cid}: a sample is missing or hit an API error; resume the sampling first")
        n = sum(bool(r["valid"]) for r in rs)
        passes[n] += 1
        if 0 < n < SAMPLES:
            kept.append((cases[cid], rs))
    return kept, passes


def _row(case: dict, rs: list[dict]) -> dict:
    return dict(id=case["id"], prompt=[dict(role="system", content=llm.SYSTEM), dict(role="user", content=case["prompt"])],
                completions=[[dict(role="assistant", content=r["raw"])] for r in rs],
                rewards=[1.0 if r["valid"] else 0.0 for r in rs])


def _write(kept: list[tuple[dict, list[dict]]], out: Path, manifest: Path, prompts: int, **extra) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(_row(c, rs)) + "\n" for c, rs in kept).encode()
    out.write_bytes(data)
    entry = dict(policy=POLICY, samples=SAMPLES, prompts=prompts, rows=len(kept), bytes=len(data),
                 sha256=hashlib.sha256(data).hexdigest(), **extra,
                 kept_by_group=dict(sorted(Counter(c["group"] for c, _ in kept).items())))
    manifest.write_text(json.dumps(entry, indent=1) + "\n")
    print(json.dumps(entry, indent=1))


def cmd_build() -> None:
    kept, passes = _groups(PROMPTS, GRPO_RESULTS, _train_cases())
    _write(kept, OUT, MANIFEST, prompts=sum(passes.values()),
           pass_at_8=dict(sorted(passes.items())))


def cmd_select_healthy() -> None:
    m = json.loads((D.SPLITS_DIR / "train.json").read_text())
    taken = set(json.loads(PROMPTS.read_text())["ids"])
    pool = sorted(e["id"] for e in m["entries"] if e["group"] == "healthy" and e["id"] not in taken)
    ids = sorted(random.Random(SEED + 1).sample(pool, EXTRA_HEALTHY))
    PROMPTS_HEALTHY.write_text(json.dumps(dict(split="train", train_sha256=m["split_sha256"], seed=SEED + 1,
                                               excludes="prompts.json", ids=ids), indent=1) + "\n")
    print(f"{len(ids)} of {len(pool)} remaining healthy train prompts -> {PROMPTS_HEALTHY}")


def _z_norm(rewards: list[float]) -> list[float]:
    # Halo's advantage_method z_norm: sample std (ddof 1) and its 1e-4 epsilon
    n, m = len(rewards), sum(rewards) / len(rewards)
    sd = (sum((x - m) ** 2 for x in rewards) / (n - 1)) ** 0.5
    return [(x - m) / (sd + 1e-4) for x in rewards]


def _verdict_mass(case: dict, rs: list[dict]) -> float:
    """z_norm advantage the group puts on its failed answers that misjudge health: any failed answer on a healthy deck
    (a false alarm, or no verdict), or a "healthy" verdict on a faulty deck. Negative."""
    adv = _z_norm([1.0 if r["valid"] else 0.0 for r in rs])
    healthy = case["group"] == "healthy"
    return sum(a for r, a in zip(rs, adv) if not r["valid"] and
               (healthy or (isinstance(r["answer"], dict) and r["answer"].get("verdict") == "healthy")))


def cmd_build_balanced() -> None:
    cases = _train_cases()
    first, passes = _groups(PROMPTS, GRPO_RESULTS, cases)
    extra, passes_healthy = _groups(PROMPTS_HEALTHY, GRPO_HEALTHY_RESULTS, cases)
    healthy = [g for g in first + extra if g[0]["group"] == "healthy"]
    faulty = [g for g in first + extra if g[0]["group"] != "healthy"]
    mass = lambda gs: -sum(_verdict_mass(*g) for g in gs)  # noqa: E731
    before = dict(false_alarm=round(mass(healthy), 1), healthy_on_faulty=round(mass(faulty), 1))
    # drop random groups that carry the heavier side's mass until the next drop would overshoot; the rest stay
    heavy, light = (faulty, healthy) if mass(faulty) > mass(healthy) else (healthy, faulty)
    excess = mass(heavy) - mass(light)
    carriers = [g for g in heavy if _verdict_mass(*g) < 0]
    random.Random(SEED).shuffle(carriers)
    dropped = []
    for g in carriers:
        if excess < -_verdict_mass(*g) / 2:
            break
        excess += _verdict_mass(*g)
        dropped.append(g[0]["id"])
    gone = set(dropped)
    healthy = [g for g in healthy if g[0]["id"] not in gone]
    faulty = [g for g in faulty if g[0]["id"] not in gone]
    kept = sorted(healthy + faulty, key=lambda g: g[0]["id"])
    _write(kept, OUT_BALANCED, MANIFEST_BALANCED,
           prompts=sum(passes.values()) + sum(passes_healthy.values()),
           pass_at_8=dict(sorted(passes.items())), pass_at_8_extra_healthy=dict(sorted(passes_healthy.items())),
           verdict_mass_before=before,
           verdict_mass_after=dict(false_alarm=round(mass(healthy), 1), healthy_on_faulty=round(mass(faulty), 1)),
           dropped=len(dropped), groups=dict(healthy=len(healthy), faulty=len(faulty)))


if __name__ == "__main__":
    {"select": cmd_select, "build": cmd_build, "select-healthy": cmd_select_healthy,
     "build-balanced": cmd_build_balanced}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
