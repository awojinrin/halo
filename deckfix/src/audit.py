"""Shortcut audit of the generated splits: can the fix be read off the class or a memorized value?

  python audit.py            all four checks; writes ../splits/audit.json and prints a summary

1 value diversity   distinct target values per class and keyword across train, val and test
2 lookup baseline   per class, the most common train edit with its most common value, given the TRUE class (an
                    upper bound for any class guesser), graded with OPM on val and the hard tier
3 base diversity    distinct base decks per split, overlaps between splits, exact duplicates after normalizing,
                    and each eval deck's nearest train deck by shingle Jaccard against the train-to-train level
4 brief facts       for each silent variant, the brief fact that pins the fix and how much it varies
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import shutil
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

import dataset as D
import grade
import sim

OUT = D.SPLITS_DIR / "audit.json"
SPLITS = ["train", "val", "test", "hard"]


def load(split: str) -> list[dict]:
    return [json.loads(p.read_bytes()) for p in sorted((D.DATA / split).glob("*.json"))]


def _label(case: dict) -> str:
    n = case["truth"]["name"]
    return "+".join(n) if isinstance(n, list) else n


# ------------------------------------------------------------------ 1 value diversity

def value_diversity(cases: list[dict]) -> dict:
    vals: dict[str, Counter] = defaultdict(Counter)
    for c in cases:
        for e in c["truth"]["fix"]:
            key = f"{_label(c)} | {e['op']} {e.get('keyword', '')}"
            v = e.get("body") if e["op"] == "replace" else (e.get("factor"), e.get("column"), e.get("new"), e.get("after"))
            vals[key][json.dumps(v)] += 1
    return {k: dict(n=sum(c.values()), distinct=len(c), top_share=round(c.most_common(1)[0][1] / sum(c.values()), 3))
            for k, c in sorted(vals.items())}


# ------------------------------------------------------------------ 2 lookup baseline

def lookup_table(train: list[dict]) -> dict[str, list[dict]]:
    """Per class name: its most common full fix (edit list with values) in train."""
    by_cls: dict[str, Counter] = defaultdict(Counter)
    for c in train:
        if not isinstance(c["truth"]["name"], list):
            by_cls[c["truth"]["name"]][json.dumps(c["truth"]["fix"], sort_keys=True)] += 1
    return {k: json.loads(v.most_common(1)[0][0]) for k, v in by_cls.items()}


def _grade_lookup(args) -> dict:
    case, table = args
    names = case["truth"]["name"] if isinstance(case["truth"]["name"], list) else [case["truth"]["name"]]
    edits = [e for n in names for e in table.get(n, [])]
    text, meta = D.base(case["seed"])
    wd = sim.RUN_ROOT / "audit" / case["id"]
    try:
        g = grade.evaluate(case["deck"], edits, grade.reference(text, meta, wd), meta, wd / "cand")
    finally:
        shutil.rmtree(wd, ignore_errors=True)
    healthy = case["truth"]["cls"] == 0
    return dict(id=case["id"], label=_label(case), known=all(n in table for n in names),
                valid=bool(g["valid"] and (not healthy or not edits)))


def lookup_baseline(table: dict, cases: list[dict]) -> dict:
    with ThreadPoolExecutor(D.POOL) as ex:
        rows = list(ex.map(_grade_lookup, [(c, table) for c in cases]))
    per: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in rows:
        per[r["label"]][0] += r["valid"]
        per[r["label"]][1] += 1
    faulty = [r for r in rows if r["label"] != "healthy"]
    return dict(valid=sum(r["valid"] for r in rows), n=len(rows),
                faulty_valid=sum(r["valid"] for r in faulty), faulty_n=len(faulty),
                per_class={k: f"{v[0]}/{v[1]}" for k, v in sorted(per.items())})


# ------------------------------------------------------------------ 3 base diversity and near duplicates

def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", "\n".join(l.split("--", 1)[0] for l in text.splitlines())).strip()


def _shingles(text: str, k: int = 5) -> set[int]:
    t = _normalize(text).split()
    return {hash(" ".join(t[i:i + k])) for i in range(len(t) - k + 1)}


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a or b else 1.0


def base_diversity(split_cases: dict[str, list[dict]]) -> dict:
    base_sha, norm_sha, params = {}, {}, {}
    for s, cs in split_cases.items():
        base_sha[s] = {hashlib.sha256(D.base(c["seed"])[0].encode()).hexdigest() for c in cs}
        norm_sha[s] = {hashlib.sha256(_normalize(c["deck"]).encode()).hexdigest() for c in cs}
        params[s] = set()
        for c in cs:
            m = D.base(c["seed"])[1]
            params[s].add(json.dumps([m[k] for k in ("nx", "ny", "nz", "dz", "top", "owc", "p_init", "kmin", "kmax",
                                                      "rho_o", "rho_w", "muo", "muw", "swc", "sor", "krwmax")]))
    overlaps = {f"{a}~{b}": dict(base_decks=len(base_sha[a] & base_sha[b]), param_sets=len(params[a] & params[b]),
                                 normalized_decks=len(norm_sha[a] & norm_sha[b]))
                for i, a in enumerate(SPLITS) for b in SPLITS[i + 1:]}
    # nearest train deck for every eval deck, against the train-to-train level on random pairs
    train_sh = [_shingles(c["deck"]) for c in split_cases["train"]]
    rng = random.Random(0)
    tt = [_jaccard(train_sh[i], train_sh[j]) for i, j in (rng.sample(range(len(train_sh)), 2) for _ in range(2000))]
    nearest = {}
    for s in ("val", "test", "hard"):
        best = [max(_jaccard(sh, t) for t in train_sh) for sh in (_shingles(c["deck"]) for c in split_cases[s])]
        nearest[s] = dict(max=round(max(best), 3), median=round(median(best), 3))
    # train-to-train nearest neighbour for a sample, the like-for-like comparison
    sample = rng.sample(range(len(train_sh)), 150)
    tt_nn = [max(_jaccard(train_sh[i], train_sh[j]) for j in range(len(train_sh)) if j != i) for i in sample]
    return dict(per_split={s: dict(cases=len(cs), base_decks=len(base_sha[s]), param_sets=len(params[s]))
                           for s, cs in split_cases.items()},
                overlaps=overlaps, nearest_train_jaccard=nearest,
                train_pair_jaccard=dict(median=round(median(tt), 3), max=round(max(tt), 3)),
                train_nearest_neighbour_jaccard=dict(median=round(median(tt_nn), 3), max=round(max(tt_nn), 3)))


# ------------------------------------------------------------------ 4 brief facts

BRIEF_FACT = {  # variant: (meta field the fix depends on, how the brief states it), or a units/physics settlement
    "unit_swap": ("top", "depths and pressure in the deck's units"),
    "perm_div1000": ("kmin", "permeability range in mD"), "perm_x1000": ("kmin", "permeability range in mD"),
    "density_swap": ("rho_o", "oil API gravity (oil lighter than brine)"),
    "owc_wrong_unit": ("owc", "logged oil-water contact"), "owc_elevation": ("owc", "logged oil-water contact"),
    "owc_layer_up": ("owc", "logged oil-water contact"), "owc_layer_down": ("owc", "logged oil-water contact"),
    "equil_pressure_unit": ("p_init", "pressure at datum"), "tops_unit": ("top", "reservoir top depth"),
    "density_unit": ("rho_o", "oil API gravity"), "inj_rate_unit": (None, "injection balancing production"),
    "krw_endpoint_half": ("krwmax", "water relative permeability at residual oil"),
    "oil_visc_pas": (None, "units: 1000x below any oil (Pa.s typed as cP)"),
    "water_visc_pas": (None, "units: 1000x below any brine (Pa.s typed as cP)"),
    "poro_percent": (None, "porosity range, a fraction"), "poro_div10": (None, "porosity range, a fraction"),
    "dz_x10": ("H", "gross thickness"), "dz_div10": ("H", "gross thickness"),
    "prod_bhp_above_initial": ("bhp_prod", "producer's minimum bottom-hole pressure (probe briefs only)"),
    "prod_bhp_x10": ("bhp_prod", "producer's minimum bottom-hole pressure (probe briefs only)"),
    "water_missing": (None, "oil-water waterflood, no free gas"),
    "gas_for_water": (None, "oil-water waterflood, no free gas"),
}


def brief_facts(cases: list[dict]) -> dict:
    out: dict[str, dict] = {}
    for c in cases:
        for v in c["truth"]["variant"].split("+"):
            if v not in BRIEF_FACT:
                continue
            field, how = BRIEF_FACT[v]
            o = out.setdefault(v, dict(stated_as=how, n=0, values=set()))
            o["n"] += 1
            if field:
                o["values"].add(D.base(c["seed"])[1][field])
    return {v: dict(stated_as=o["stated_as"], n=o["n"], distinct_values=len(o["values"]) or None)
            for v, o in sorted(out.items())}


if __name__ == "__main__":
    split_cases = {s: load(s) for s in SPLITS}
    print({s: len(c) for s, c in split_cases.items()}, flush=True)
    report = dict(value_diversity=value_diversity(split_cases["train"] + split_cases["val"] + split_cases["test"]))
    table = lookup_table(split_cases["train"])
    report["lookup_baseline"] = {s: lookup_baseline(table, split_cases[s]) for s in ("val", "hard")}
    print("lookup:", json.dumps(report["lookup_baseline"], indent=1), flush=True)
    report["base_diversity"] = base_diversity(split_cases)
    print("base:", json.dumps(report["base_diversity"], indent=1), flush=True)
    report["brief_facts"] = brief_facts(sum(split_cases.values(), []))
    OUT.write_text(json.dumps(report, indent=1) + "\n")
    low = {k: v for k, v in report["value_diversity"].items() if v["top_share"] > 0.5 and v["n"] >= 20 and "| scale" not in k}
    print("non-scale fixes whose most common value covers over half the cases:", low or "none")
    print("brief facts:", json.dumps(report["brief_facts"], indent=1))
