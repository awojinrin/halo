"""Offline GRPO rows from the policy's own samples on train decks, graded by OPM.

  python grpo.py select            pick the train prompts (weighted toward the weak classes); writes ../grpo/prompts.json
  python grpo.py build             8 graded samples a prompt -> DECKFIX_DATA/grpo/train.jsonl, prompts with pass@8 in 1..7
                                   only; records counts and the sha256 in ../splits/grpo.json

Sampling and grading are `pilot.py eval vllm-<policy>-nothink@0 ... @7 --split train --ids <prompts>` with
DECKFIX_RESULTS=GRPO_RESULTS (see ../README.md). Train decks only: val, test and hard never reach a GRPO row.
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
MANIFEST = D.SPLITS_DIR / "grpo.json"
OUT = D.DATA / "grpo" / "train.jsonl"
GRPO_RESULTS = Path(os.environ.get("DECKFIX_GRPO_RESULTS", Path.home() / "deckfix-grpo"))
POLICY = "vllm-lightning-resft-e2-nothink"
SAMPLES = 8
SEED = 0
# prompts per train group: the classes re-SFT epoch 2 misses on val (c6 25/36, c4 29/36, two-fault 30/36) get the
# most; every other trained class and healthy decks keep a share, so a gain there cannot come from new false alarms
PER_GROUP = {"c6": 160, "c4": 160, "two_fault": 200, "healthy": 160,
             "c1": 40, "c3": 40, "c5": 40, "c8": 40, "c10": 40, "c12": 40, "c13": 40}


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


def cmd_build() -> None:
    sel = json.loads(PROMPTS.read_text())
    cases = {json.loads(p.read_bytes())["id"]: json.loads(p.read_bytes()) for p in (D.DATA / "train").glob("*.json")}
    answers = {}
    for k in range(SAMPLES):
        path = GRPO_RESULTS / f"eval_train_{POLICY}@{k}.json"
        answers[k] = {r["id"]: r for r in json.loads(path.read_text())}
    rows, passes, groups_kept = [], Counter(), Counter()
    for cid in sel["ids"]:
        rs = [answers[k].get(cid) for k in range(SAMPLES)]
        if any(r is None or r["api_error"] for r in rs):
            raise SystemExit(f"{cid}: a sample is missing or hit an API error; resume the sampling first")
        rewards = [1.0 if r["valid"] else 0.0 for r in rs]
        n = int(sum(rewards))
        passes[n] += 1
        if not 0 < n < SAMPLES:
            continue
        case = cases[cid]
        groups_kept[case["group"]] += 1
        rows.append(dict(id=cid, prompt=[dict(role="system", content=llm.SYSTEM), dict(role="user", content=case["prompt"])],
                         completions=[[dict(role="assistant", content=r["raw"])] for r in rs], rewards=rewards))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(r) + "\n" for r in rows).encode()
    OUT.write_bytes(data)
    entry = dict(policy=POLICY, samples=SAMPLES, prompts=len(sel["ids"]), rows=len(rows), bytes=len(data),
                 sha256=hashlib.sha256(data).hexdigest(), pass_at_8=dict(sorted(passes.items())),
                 kept_by_group=dict(sorted(groups_kept.items())))
    MANIFEST.write_text(json.dumps(entry, indent=1) + "\n")
    print(json.dumps(entry, indent=1))


if __name__ == "__main__":
    {"select": cmd_select, "build": cmd_build}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
