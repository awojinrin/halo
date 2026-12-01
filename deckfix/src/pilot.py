"""Day-0 pilot.

  python pilot.py sort              inject every fault variant into 4 base decks; record which stop and which run,
                                    which grader gates catch each, and check the ground-truth fix passes
  python pilot.py cases             build the frontier test set (silent faults, healthy controls, crash faults)
  python pilot.py eval MODEL [...]  ask a model to audit/repair each case, apply its edits, grade them
  python pilot.py resume MODEL ...  re-ask only the cases that hit API errors
  python pilot.py regrade MODEL ... re-score stored answers with the current harness (no API calls)
  python pilot.py check [CASE ...]  grade every case's ground-truth fix; all must pass (no API calls)
"""
from __future__ import annotations

import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from deck import apply_edits
import faults as F
import gen
import grade
import llm
import sim

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
POOL = 12


def base(name: str) -> tuple[str, dict]:
    return gen.spe1() if name == "spe1" else gen.generate(int(name[3:]))


# ------------------------------------------------------------------ sort

def sort_base(name: str) -> list[dict]:
    text, meta = base(name)
    wd = sim.RUN_ROOT / "sort" / name
    ref = grade.reference(text, meta, wd)
    rows = [dict(base=name, cls=0, variant="healthy", ref_elapsed=ref["elapsed"], ref_shutin=ref["shutin"],
                 ref_matbal=ref["matbal"], ref_flags=ref["flags"], ref_messages=ref["messages"][:5])]
    base_msgs = set(ref["messages"])
    for f in F.all_faults(text, meta):
        faulted, _ = apply_edits(text, f.inject)
        tag = f"c{f.cls}_{f.variant}"
        as_is = grade.evaluate(faulted, [], ref, meta, wd / tag / "asis")
        gt = grade.evaluate(faulted, f.fix, ref, meta, wd / tag / "gtfix")
        new_msgs = [m for m in as_is["messages"] if m not in base_msgs]
        rows.append(dict(
            base=name, cls=f.cls, variant=f.variant, description=f.description,
            stops=not as_is["gate_runs"], rc=as_is["rc"], new_messages=new_msgs[:4],
            caught_by=[g for g in ("consistency", "matbal", "equilibrium", "ref") if not as_is[f"gate_{g}"]]
            if as_is["gate_runs"] else ["runs"],
            ref_max_err=as_is.get("ref_max_err"), shutin=as_is.get("shutin"), flags=as_is["consistency_flags"],
            gt_valid=gt["valid"], gt_detail={k: gt.get(k) for k in ("rc", "ref_max_err", "gate_equilibrium", "consistency_flags", "edit_log")},
        ))
    return rows


def cmd_sort() -> None:
    names = ["gen1", "gen2", "gen3", "spe1"]
    with ThreadPoolExecutor(len(names)) as ex:
        rows = [r for rs in ex.map(sort_base, names) for r in rs]
    (RES / "sort.json").write_text(json.dumps(rows, indent=1))
    lines = ["| base | # | class | variant | outcome | new log messages | caught by (if it runs) | ref err | GT fix valid |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["cls"] == 0:
            lines.append(f"| {r['base']} | - | healthy | reference | runs ({r['ref_elapsed']} s) | {len(r['ref_messages'])} | "
                         f"shut-in dSw {r['ref_shutin']['dsw']} dP {r['ref_shutin']['dp']}; matbal {r['ref_matbal']:.1e}; flags {len(r['ref_flags'])} | - | - |")
            continue
        out = "STOPS" if r["stops"] else "runs"
        msgs = "; ".join(m[:90] for m in r["new_messages"][:2]) or "-"
        err = f"{r['ref_max_err']:.3f}" if r["ref_max_err"] is not None else "-"
        lines.append(f"| {r['base']} | {r['cls']} | {F.CLASSES[r['cls']]} | {r['variant']} | {out} | {msgs} | "
                     f"{', '.join(r['caught_by']) or 'NOTHING'} | {err} | {'yes' if r['gt_valid'] else 'NO'} |")
    (RES / "sort.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------ cases

def build_case(spec: dict) -> dict:
    text, meta = base(spec["base"])
    wd = sim.RUN_ROOT / "cases" / spec["id"]
    ref = grade.reference(text, meta, wd)
    if spec["cls"]:
        f = F.make(spec["cls"], spec["variant"], text, meta)
        faulted, _ = apply_edits(text, f.inject)
        truth = dict(cls=f.cls, name=f.name, variant=f.variant, description=f.description, fix=f.fix)
    else:
        faulted, truth = text, dict(cls=0, name="healthy", variant="healthy", description="no fault", fix=[])
    run = sim.run(sim.with_summary(faulted, meta), wd / "faulted")
    s = run["summary"]
    days = s["TIME"][-1] if s and "TIME" in s else 0.0
    mode = "audit" if run["rc"] == 0 and grade.completed(s, ref["end"]) else "repair"
    case = dict(id=spec["id"], group=spec["group"], base=spec["base"], mode=mode, brief=meta["brief"], deck=faulted,
                phases=meta["phases"], truth=truth,
                run=dict(rc=run["rc"], days=days, planned_days=ref["end"], messages=run["messages"], summary=s))
    case["prompt"] = llm.build_prompt(case)
    return case


def cmd_cases() -> None:
    sort = json.loads((RES / "sort.json").read_text())
    stopping = {(r["cls"], r["variant"]) for r in sort if r["cls"] in F.CRASH and r["stops"] and r["base"].startswith("gen")}
    rng = random.Random(7)
    specs, seed = [], 100

    # SPE1 only where the sort pass showed the fault runs and visibly changes the results
    spe1_ok = {(r["cls"], r["variant"]) for r in sort if r["base"] == "spe1" and r["cls"] and not r["stops"]
               and (r["ref_max_err"] or 0) > 0.1}

    def add(group: str, cls: int, variant: str, b: str | None = None):
        nonlocal seed
        seed += 1
        specs.append(dict(id=f"c{cls}_{variant}_{seed}", group=group, cls=cls, variant=variant, base=b or f"gen{seed}"))

    for cls in sorted(F.SILENT):
        for i in range(4):
            v = rng.choice(F.variants(cls, gen.generate(seed + 1)[1]))
            add("silent", cls, v, "spe1" if (i == 3 and (cls, v) in spe1_ok) else None)
    # found by the sort pass: faults expected to stop the run that OPM runs anyway
    for v in ("completion_outside", "inj_rate_x1000"):
        for _ in range(2):
            add("silent_found", 2 if v == "completion_outside" else 3, v)
    for i in range(5):
        add("healthy", 0, "healthy", "spe1" if i == 4 else None)
    for cls in sorted(F.CRASH):
        vs = [v for (c, v) in sorted(stopping) if c == cls]
        for v in vs[:2]:
            add("crash", cls, v)
    with ThreadPoolExecutor(POOL) as ex:
        cases = list(ex.map(build_case, specs))
    out = RES / "cases"
    out.mkdir(exist_ok=True)
    for c in cases:
        (out / f"{c['id']}.json").write_text(json.dumps(c, indent=1))
    print(f"{len(cases)} cases:", {m: sum(c['mode'] == m for c in cases) for m in ('audit', 'repair')})
    for c in cases:
        print(f"  {c['id']:<36} {c['mode']:<7} {c['truth']['description']}")


# ------------------------------------------------------------------ eval

UNFIXABLE = {"array_count"}  # missing array values are unknowable from the summarized deck: breaks the one-fix rule


def score(model: str, case: dict, ans: dict, resp: dict) -> dict:
    text, meta = base(case["base"])
    wd = sim.RUN_ROOT / "eval" / model / case["id"]
    ref = grade.reference(text, meta, wd)
    g = grade.evaluate(case["deck"], ans["edits"], ref, meta, wd)
    healthy = case["truth"]["cls"] == 0
    group = "excluded" if case["truth"]["variant"] in UNFIXABLE else case["group"]
    return dict(id=case["id"], group=group, model=model, mode=case["mode"], truth=case["truth"]["name"],
                variant=case["truth"]["variant"], answer=ans, raw=resp.get("text", "")[:4000], usage=resp.get("usage", {}),
                latency=resp.get("latency", 0), api_error=resp.get("error"), attempts=resp.get("attempts"),
                class_correct=(ans["fault_class"] == case["truth"]["name"]),
                false_alarm=healthy and bool(ans["edits"]),
                valid=(g["valid"] and (not healthy or not ans["edits"])),
                grade=g)


RAW = RES / "raw"  # every successful API answer, saved before grading so a harness error never costs quota


def eval_case(model: str, case: dict) -> dict:
    cache = RAW / model / f"{case['id']}.json"
    if cache.exists():
        resp = json.loads(cache.read_text())
    else:
        resp = llm.call(model, case["prompt"])
        cache.parent.mkdir(parents=True, exist_ok=True)
        # one line per case with every attempt, so quota use can be accounted for afterwards
        with (RAW / model / "requests.log").open("a") as log:
            log.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {case['id']} attempts={resp.get('attempts')} "
                      f"error={(resp['error'] or '')[:160]!r}\n")
        if not resp["error"]:
            cache.write_text(json.dumps(resp))
    ans = llm.parse_answer(resp["text"]) if not resp["error"] else dict(
        verdict=None, fault_class=None, diagnosis=None, edits=[], parse_error=resp["error"])
    return score(model, case, ans, resp)


def load_cases() -> dict:
    return {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in sorted((RES / "cases").glob("*.json"))}


def cmd_eval(models: list[str], resume: bool = False) -> None:
    """Ask each model about every case. With resume, only cases that hit an API error (or are missing) are re-asked."""
    sim.require_opm()  # grading needs the opm summary reader: fail before spending any API quota
    cases = load_cases()
    for model in models:
        path = RES / f"eval_{model}.json"
        old = {r["id"]: r for r in json.loads(path.read_text())} if (resume and path.exists()) else {}
        todo = [c for cid, c in cases.items() if cid not in old or old[cid]["api_error"]]
        if not todo:
            print(f"{model}: nothing to ask")
            continue
        # preflight, no quota spent: grade a cached answer if there is one, else run a reference deck
        cached = [c for c in todo if (RAW / model / f"{c['id']}.json").exists()]
        if cached:
            eval_case(model, cached[0])
        else:
            text, meta = base(todo[0]["base"])
            grade.reference(text, meta, sim.RUN_ROOT / "eval" / model / "_preflight")
        print(f"{model}: preflight ok; asking {len(todo)} cases one at a time", flush=True)

        done = dict(old)
        def save():
            path.write_text(json.dumps([done[cid] for cid in cases if cid in done], indent=1))
        for i, c in enumerate(todo, 1):
            r = eval_case(model, c)  # sequential: a grading error stops the run after one call, not many
            done[c["id"]] = r
            save()  # progress survives a crash or a stop
            status = ("API error " + r["api_error"][:150]) if r["api_error"] else ("valid" if r["valid"] else "not valid")
            print(f"  [{i}/{len(todo)}] {c['id']}: {status} (attempts {r.get('attempts')})", flush=True)
            if r["api_error"] and llm.DAILY_CAP in r["api_error"]:
                print(f"{model}: daily cap reached, stopping. {len(todo) - i} cases left for after the reset.")
                break
        report(model, [done[cid] for cid in cases if cid in done])


def cmd_regrade(models: list[str]) -> None:
    """Re-score stored answers with the current harness (no API calls)."""
    cases = load_cases()
    for model in models:
        path = RES / f"eval_{model}.json"
        old = json.loads(path.read_text())
        def redo(r):
            resp = dict(text=r["raw"], usage=r["usage"], latency=r["latency"], error=r["api_error"])
            return score(model, cases[r["id"]], r["answer"], resp)
        with ThreadPoolExecutor(POOL) as ex:
            rows = list(ex.map(redo, old))
        path.write_text(json.dumps(rows, indent=1))
        report(model, rows)


def cmd_check(ids: list[str]) -> None:
    """Grade each case's ground-truth fix (no edits for a healthy deck): every one must pass. No API calls."""
    sim.require_opm()
    cases = load_cases()
    todo = [cases[i] for i in ids] if ids else list(cases.values())

    def check(case):
        text, meta = base(case["base"])
        wd = sim.RUN_ROOT / "check" / case["id"]
        g = grade.evaluate(case["deck"], case["truth"]["fix"], grade.reference(text, meta, wd), meta, wd)
        return case["id"], g["valid"], g.get("ref_max_err")
    with ThreadPoolExecutor(POOL) as ex:
        rows = list(ex.map(check, todo))
    for cid, ok, err in rows:
        print(f"  {cid:<36} {'pass' if ok else 'FAIL'}  ref err {err if err is None else f'{err:.4f}'}")
    bad = [cid for cid, ok, _ in rows if not ok]
    print(f"{len(rows) - len(bad)}/{len(rows)} ground-truth fixes pass")
    if bad:
        raise SystemExit(1)


def report(model: str, rows: list[dict]) -> None:
    ans = [r for r in rows if not r["api_error"]]
    def sel(group):
        return [r for r in ans if r["group"] == group]
    def rate(rs, key):
        return f"{sum(bool(r[key]) for r in rs)}/{len(rs)}" if rs else "-"
    silent, found, crash, healthy = sel("silent"), sel("silent_found"), sel("crash"), sel("healthy")
    lines = [f"## {model}", "",
             f"- Answered: {len(ans)}/{len(rows)} (the rest hit API errors and are left out of every rate below)",
             f"- Silent faults fixed (valid): {rate(silent, 'valid')}",
             f"- Silent faults, edited and ran but still wrong: {sum(bool(r['answer']['edits']) and r['grade']['ran_but_wrong'] for r in silent)}/{len(silent)}",
             f"- Silent faults, called healthy: {sum(r['answer']['verdict'] == 'healthy' for r in silent)}/{len(silent)}",
             f"- Silent fault class correct: {rate(silent, 'class_correct')}",
             f"- Pilot-found silent faults (wrapped completion, forced-through run) fixed: {rate(found, 'valid')}",
             f"- Crash faults fixed (valid): {rate(crash, 'valid')}",
             f"- Healthy decks: false alarms {sum(r['false_alarm'] for r in healthy)}/{len(healthy)}",
             f"- Tokens in/out: {sum(r['usage'].get('promptTokenCount', 0) for r in ans)}/"
             f"{sum(r['usage'].get('candidatesTokenCount', 0) + r['usage'].get('thoughtsTokenCount', 0) for r in ans)}",
             "", "| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        g = r["grade"]
        err = f"{g['ref_max_err']:.3f}" if g.get("ref_max_err") is not None else "-"
        diag = (r["answer"].get("diagnosis") or (r["api_error"] and "API error") or r["answer"].get("parse_error") or "")[:140].replace("|", "/")
        lines.append(f"| {r['id']} | {r['group']} | {r['truth']} | {r['answer'].get('fault_class')} | {r['answer'].get('verdict')} | "
                     f"{'yes' if r['valid'] else 'no'} | {'yes' if g['gate_runs'] else 'no'} | {err} | {diag} |")
    md = "\n".join(lines) + "\n"
    (RES / f"eval_{model}.md").write_text(md)
    print(md)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sort":
        cmd_sort()
    elif cmd == "cases":
        cmd_cases()
    elif cmd == "eval":
        cmd_eval(sys.argv[2:] or ["gemini-pro-latest"])
    elif cmd == "resume":
        cmd_eval(sys.argv[2:], resume=True)
    elif cmd == "regrade":
        cmd_regrade(sys.argv[2:])
    elif cmd == "check":
        cmd_check(sys.argv[2:])
    else:
        print(__doc__)
