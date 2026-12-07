"""Generated train, validation, test and hard-tier splits, each case self-checked with OPM Flow.

  python dataset.py build SPLIT [SPLIT ...]   generate, self-check, keep the first passing cases per group
  python dataset.py verify [SPLIT ...]        re-hash case files against their manifests
  python dataset.py rebuild SPLIT [SPLIT ...] build into DECKFIX_DATA and check it against the committed manifest,
                                              leaving the manifest unchanged
  python dataset.py freeze SPLIT [SPLIT ...]  mark a built split frozen: later builds may not change it

A split is a range of base-deck seeds, one case per seed, so no base deck appears in two splits. A case is kept only if
its ground-truth fix passes the grader and the unfixed deck fails it (for two-fault decks, each fix alone must fail too).
Case files go to DECKFIX_DATA (default ~/deckfix-data); manifests with a sha256 per case go to deckfix/splits/.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from deck import apply_edits
import faults as F
import gen
import grade
import llm
import sim

HERE = Path(__file__).resolve().parent
SPLITS_DIR = HERE.parent / "splits"
DATA = Path(os.environ.get("DECKFIX_DATA", Path.home() / "deckfix-data"))
POOL = int(os.environ.get("DECKFIX_POOL", "20"))
HEALTHY_SHARE = 0.2
OVERSAMPLE = 1.2       # seeds generated per kept case, to cover cases the self-check drops
# convergence drops a third to two fifths: its negative-rock-compressibility variant rarely changes the run
GROUP_OVERSAMPLE = {"c3": 1.9}
# 2 (grid_and_wells) and 7 (viscosity_scale) appear only in test; 10, 12 and 13 only in train and val
TRAIN_CLASSES = [1, 3, 4, 5, 6, 8, 10, 12, 13]
PROBE_CLASSES = [11]                  # val only: a class no training row shows, to measure transfer
PROBE_GROUPS = {f"c{c}" for c in PROBE_CLASSES}
# one keyword each, so two of them never touch the same keyword: hard's mix, and train's, which leaves out 7
TWO_FAULT_CLASSES = {"hard": [5, 6, 7, 8], "train": [5, 6, 8, 10, 12], "val": [5, 6, 8, 10, 12]}


def _groups(split: str) -> dict[str, int]:
    """Kept-case target per group: 'healthy', 'c<cls>' for one fault, 'two_fault', or a hard-tier kind."""
    if split == "hard":
        return {"healthy": 8, "two_fault": 8, "unit_slip": 8, "owc_layer": 8, "krw_endpoint": 8}
    if split == "test":
        classes = list(F.CLASSES)[:8]
        return {"healthy": 24} | {f"c{c}": 12 for c in classes}
    healthy, per_group, probe = {"train": (1200, 480, 0), "val": (100, 36, 54)}[split]
    return ({"healthy": healthy} | {f"c{c}": per_group for c in TRAIN_CLASSES} | {"two_fault": per_group}
            | {f"c{c}": probe for c in PROBE_CLASSES if probe})


FIRST_SEED = {"train": 10_000, "val": 20_000, "test": 30_000, "hard": 40_000}


def units_for(seed: int) -> str:
    """FIELD or METRIC, drawn per seed, so the unit keyword alone never tells a faulty deck from a healthy one."""
    return "FIELD" if random.Random(f"units-{seed}").random() < 0.5 else "METRIC"


def base(seed: int, producer_bhp: bool = False) -> tuple[str, dict]:
    """The base deck and meta of a dataset seed: detailed brief, in the seed's unit system."""
    return gen.generate(seed, detail=True, units=units_for(seed), producer_bhp=producer_bhp)


def specs(split: str) -> list[dict]:
    """Seeds in order, each assigned a group; groups are interleaved so any prefix keeps the mix."""
    targets = _groups(split)
    want = {g: int(n * GROUP_OVERSAMPLE.get(g, OVERSAMPLE)) + 2 for g, n in targets.items()}
    out, seed = [], FIRST_SEED[split]
    while any(want.values()):
        for g in targets:
            if want[g]:
                out.append(dict(split=split, group=g, seed=seed))
                want[g] -= 1
                seed += 1
    return out


def _faults_for(spec: dict, text: str, meta: dict) -> list[F.Fault]:
    rng = random.Random(spec["seed"] * 7919)
    g = spec["group"]
    if g == "healthy":
        return []
    if g.startswith("c"):
        cls = int(g[1:])
        return [F.make(cls, rng.choice(F.variants(cls, meta)), text, meta)]
    if g == "two_fault":
        a, b = rng.sample(TWO_FAULT_CLASSES[spec["split"]], 2)
        return [F.make(c, rng.choice(F.variants(c, meta)), text, meta) for c in (a, b)]
    cls, variants = {"unit_slip": (4, F.HARD_VARIANTS[4]), "owc_layer": (8, F.HARD_VARIANTS[8]),
                     "krw_endpoint": (9, F.HARD_VARIANTS[9])}[g]
    return [F.make(cls, rng.choice(variants), text, meta)]


def target_answer(fs: list[F.Fault]) -> dict:
    """The SFT target: the injectors' ground truth in the model's answer format."""
    if not fs:
        return dict(verdict="healthy", fault_class="healthy", diagnosis="No fault: the deck matches the brief.", edits=[])
    names = [f.name for f in fs]
    return dict(verdict="faulty", fault_class=names[0] if len(names) == 1 else names,
                diagnosis="; ".join(f.description for f in fs), edits=[e for f in fs for e in f.fix])


def build_one(spec: dict) -> tuple[dict | None, str]:
    """(case, "kept") or (None, drop reason). Runs OPM Flow 5 to 9 times; leaves no run files behind."""
    # only the probe's briefs state the producer's BHP limit: no training class turns on it, so train's briefs
    # stay as SFT saw them
    text, meta = base(spec["seed"], producer_bhp=spec["group"] in PROBE_GROUPS)
    wd = sim.RUN_ROOT / "dataset" / spec["split"] / str(spec["seed"])
    try:
        try:
            fs = _faults_for(spec, text, meta)
        except (ValueError, AssertionError) as ex:
            return None, f"injector: {ex}"[:60]
        try:
            ref = grade.reference(text, meta, wd)
        except RuntimeError:
            return None, "reference run failed"
        inject = [e for f in fs for e in f.inject]
        faulted, log = apply_edits(text, inject)
        if any(not l.startswith("ok") for l in log):
            return None, "injection edit failed"
        fix = [e for f in fs for e in f.fix]
        gt = grade.evaluate(faulted, fix, ref, meta, wd / "gt")
        if not gt["valid"]:
            return None, "ground-truth fix fails the grader"
        unfixed = None
        if fs:
            unfixed = grade.evaluate(faulted, [], ref, meta, wd / "unfixed")
            if unfixed["valid"]:
                return None, "unfixed deck passes the grader"
            for i, f in enumerate(fs if len(fs) > 1 else []):
                if grade.evaluate(faulted, f.fix, ref, meta, wd / f"only{i}")["valid"]:
                    return None, "one fix alone passes (the other fault is immaterial)"
        run = sim.run(sim.with_summary(faulted, meta), wd / "faulted")
        s = run["summary"]
        days = s["TIME"][-1] if s and "TIME" in s else 0.0
        mode = "audit" if run["rc"] == 0 and grade.completed(s, ref["end"]) else "repair"
        truth = (dict(cls=0, name="healthy", variant="healthy", description="no fault", fix=[]) if not fs else
                 dict(cls=fs[0].cls if len(fs) == 1 else [f.cls for f in fs],
                      name=fs[0].name if len(fs) == 1 else [f.name for f in fs],
                      variant="+".join(f.variant for f in fs), description="; ".join(f.description for f in fs),
                      fix=fix))
        cid = f"{spec['split']}_{spec['seed']}_{spec['group']}_{truth['variant']}".replace("+", "_")
        case = dict(id=cid, split=spec["split"], tier="hard" if spec["split"] == "hard" else "standard",
                    group=spec["group"], seed=spec["seed"], base=meta["base"], units=meta["units"], mode=mode,
                    brief=meta["brief"],
                    deck=faulted, phases=meta["phases"], truth=truth,
                    run=dict(rc=run["rc"], days=days, planned_days=ref["end"], messages=run["messages"], summary=s),
                    check=dict(gt_ref_err=gt.get("ref_max_err"),
                               unfixed_runs=unfixed["gate_runs"] if unfixed else None,
                               unfixed_ref_err=unfixed.get("ref_max_err") if unfixed else None))
        case["prompt"] = llm.build_prompt(case)
        case["target"] = json.dumps(target_answer(fs))
        return case, "kept"
    finally:
        shutil.rmtree(wd, ignore_errors=True)


def canonical(case: dict) -> bytes:
    return json.dumps(case, sort_keys=True, separators=(",", ":")).encode()


def _manifest_path(split: str) -> Path:
    return SPLITS_DIR / f"{split}.json"


def _split_hash(entries: list[dict]) -> str:
    return hashlib.sha256("".join(f"{e['id']} {e['sha256']}\n" for e in entries).encode()).hexdigest()


def cmd_build(split: str, rebuild: bool = False) -> None:
    """Build a split's case files and write its manifest. rebuild=True compares the build with the committed manifest
    instead of writing it, and exits non-zero on any difference."""
    mpath = _manifest_path(split)
    frozen = mpath.exists() and json.loads(mpath.read_text()).get("frozen")
    if frozen and not rebuild:
        raise SystemExit(f"{split} is frozen ({mpath.name}); `verify` checks it, nothing rebuilds it.")
    sim.require_opm()
    todo = specs(split)
    targets = _groups(split)
    print(f"{split}: {len(todo)} seeds for {sum(targets.values())} cases, {POOL} workers", flush=True)
    results: dict[int, tuple[dict | None, str]] = {}
    with ThreadPoolExecutor(POOL) as ex:
        for i, (spec, res) in enumerate(zip(todo, ex.map(build_one, todo)), 1):
            results[spec["seed"]] = res
            if i % 200 == 0:
                print(f"  {i}/{len(todo)} built", flush=True)
    kept, dropped = Counter(), Counter()
    out_dir = DATA / split
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    entries = []
    for spec in todo:  # seed order: the first passing cases of each group are kept
        case, why = results[spec["seed"]]
        if case is None:
            dropped[f"{spec['group']}: {why}"] += 1
            continue
        if kept[spec["group"]] >= targets[spec["group"]]:
            continue
        kept[spec["group"]] += 1
        data = canonical(case)
        (out_dir / f"{case['id']}.json").write_bytes(data)
        entries.append(dict(id=case["id"], seed=case["seed"], group=case["group"], cls=case["truth"]["cls"],
                            variant=case["truth"]["variant"], mode=case["mode"], bytes=len(data),
                            sha256=hashlib.sha256(data).hexdigest()))
    short = {g: (kept[g], n) for g, n in targets.items() if kept[g] < n}
    manifest = dict(split=split, frozen=False, seeds=[todo[0]["seed"], todo[-1]["seed"]], cases=len(entries),
                    groups=dict(kept), short_of_target=short, dropped=dict(sorted(dropped.items())),
                    split_sha256=_split_hash(entries), entries=entries)
    if rebuild:
        want = json.loads(mpath.read_text())["split_sha256"]
        same = manifest["split_sha256"] == want
        print(f"{split}: rebuilt {len(entries)} cases, split sha256 {manifest['split_sha256']} "
              f"{'matches' if same else 'DIFFERS FROM'} the manifest's", flush=True)
        if not same:
            raise SystemExit(1)
        return
    SPLITS_DIR.mkdir(exist_ok=True)
    mpath.write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"{split}: kept {len(entries)} {dict(kept)}; short {short or 'none'}; "
          f"{sum(dropped.values())} dropped: {dict(dropped)}", flush=True)


def cmd_verify(split: str, root: Path = DATA) -> bool:
    m = json.loads(_manifest_path(split).read_text())
    bad = []
    for e in m["entries"]:
        p = root / split / f"{e['id']}.json"
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"]:
            bad.append(e["id"])
    ok = not bad and _split_hash(m["entries"]) == m["split_sha256"]
    print(f"{split}: {len(m['entries']) - len(bad)}/{len(m['entries'])} case files match"
          f"{'' if ok else f'; MISMATCH: {bad[:5]}'}{' (frozen)' if m.get('frozen') else ''}")
    return ok


def cmd_freeze(split: str) -> None:
    mpath = _manifest_path(split)
    m = json.loads(mpath.read_text())
    if not cmd_verify(split):
        raise SystemExit(f"{split}: case files do not match the manifest; not freezing")
    m["frozen"] = True
    mpath.write_text(json.dumps(m, indent=1) + "\n")
    print(f"{split}: frozen, split sha256 {m['split_sha256']}")


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if cmd == "build":
        for s in args:
            cmd_build(s)
    elif cmd == "rebuild":
        for s in args:
            cmd_build(s, rebuild=True)
    elif cmd == "verify":
        sys.exit(0 if all([cmd_verify(s) for s in args or ["train", "val", "test", "hard"]]) else 1)
    elif cmd == "freeze":
        for s in args:
            cmd_freeze(s)
    else:
        print(__doc__)
