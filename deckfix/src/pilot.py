"""Day-0 pilot.

  python pilot.py sort              inject every fault variant into 4 base decks; record which stop and which run,
                                    which grader gates catch each, and check the ground-truth fix passes
  python pilot.py cases             build the frontier test set (silent faults, healthy controls, crash faults)
  python pilot.py eval MODEL [...]  ask a model to audit/repair each case, apply its edits, grade them;
                                    MODEL@SEED seeds every request from SEED and the case id
        [--split test,hard]         the frozen dataset splits instead of the 33 pilot cases
        [--concurrency N]           N requests in flight, self-hosted vllm-* routes only
        [--ids ID,...]              only these cases (a plumbing check)
  python pilot.py resume MODEL ...  re-ask only the cases that hit API errors (same options)
  python pilot.py regrade MODEL ... re-score stored answers with the current harness (no API calls; --split;
                                    --keep-runs reuses the stored simulator grades)
  python pilot.py summary MODEL ... one JSON line per model: decks handled correctly over the splits (--split)
  python pilot.py check [CASE ...]  grade every case's ground-truth fix; all must pass (no API calls)
"""
from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import random
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

import dataset as D
from deck import apply_edits
import faults as F
import gen
import grade
import llm
import sim

ROOT = Path(__file__).resolve().parent.parent
RES = Path(os.environ.get("DECKFIX_RESULTS", ROOT / "results"))  # the organizers' rerun writes outside the repo
RES.mkdir(parents=True, exist_ok=True)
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


def case_base(case: dict) -> tuple[str, dict]:
    """The clean base deck a case was made from: a dataset seed in its own units, or a pilot base name."""
    return D.base(case["seed"]) if "seed" in case else base(case["base"])


def _same_class(answer, truth) -> bool:
    if isinstance(truth, list):  # a two-fault deck: the classes in any order
        return isinstance(answer, list) and sorted(map(str, answer)) == sorted(truth)
    return answer == truth


def score(model: str, case: dict, ans: dict, resp: dict, g: dict | None = None) -> dict:
    """One graded row; g, a stored simulator grade of the same answer, skips the runs."""
    if g is None:
        text, meta = case_base(case)
        wd = sim.RUN_ROOT / "eval" / model / case["id"]
        g = grade.evaluate(case["deck"], ans["edits"], grade.reference(text, meta, wd), meta, wd)
    healthy = case["truth"]["cls"] == 0
    # a healthy deck is passed only by an answer that parses, says healthy and edits nothing
    kept = healthy and not ans.get("parse_error") and ans["verdict"] == "healthy" and not ans["edits"]
    group ="excluded" if case["truth"]["variant"] in UNFIXABLE else case["group"]
    return dict(id=case["id"], split=case.get("split", "pilot"), group=group, model=model, mode=case["mode"],
                truth=case["truth"]["name"], variant=case["truth"]["variant"], answer=ans,
                raw=resp.get("text", "")[:4000], usage=resp.get("usage", {}), latency=resp.get("latency", 0),
                api_error=resp.get("error"), attempts=resp.get("attempts"),
                class_correct=_same_class(ans["fault_class"], case["truth"]["name"]),
                false_alarm=healthy and not kept,
                valid=g["valid"] and (kept or not healthy),
                grade=g)


RAW = RES / "raw"  # every successful API answer, saved before grading so a harness error never costs quota
_log_lock = threading.Lock()


def ask(model: str, case: dict) -> dict:
    """The model's response to a case: the cached answer if there is one, else one request, cached on success."""
    cache = RAW / model / f"{case['id']}.json"
    if cache.exists():
        return json.loads(cache.read_text()) | dict(cached=True)
    resp = llm.call(model, case["prompt"], seed=llm.request_seed(model, case["id"]))
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not resp["error"]:
        cache.write_text(json.dumps(resp))
    # one line per case with every attempt, so quota use can be accounted for afterwards
    with _log_lock, (RAW / model / "requests.log").open("a") as log:
        log.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {case['id']} attempts={resp.get('attempts')} "
                  f"error={(resp['error'] or '')[:160]!r}\n")
    return resp


def grade_answer(model: str, case: dict, resp: dict) -> dict:
    ans = llm.parse_answer(resp["text"]) if not resp["error"] else dict(
        verdict=None, fault_class=None, diagnosis=None, edits=[], parse_error=resp["error"])
    # route: where the cached answer came from, which can differ from today's settings (a Gemini answer from the free
    # tier or from OpenRouter, the same model either way); answers cached before it was recorded have none
    return score(model, case, ans, resp) | dict(settings=llm.request_settings(model), route=resp.get("route"),
                                                cost_usd=llm.cost_usd(model, resp.get("usage") or {}))


def eval_case(model: str, case: dict) -> dict:
    return grade_answer(model, case, ask(model, case))


def load_cases(splits: list[str] | None = None) -> dict:
    """The pilot's 33 cases, or the cases of dataset splits after checking each file against its manifest."""
    if not splits:
        return {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in sorted((RES / "cases").glob("*.json"))}
    out = {}
    for split in splits:
        root = ROOT / "data" if (ROOT / "data" / split).is_dir() else D.DATA  # frozen splits are committed
        if not D.cmd_verify(split, root):
            raise SystemExit(f"{split}: case files under {root} do not match the manifest")
        out |= {json.loads(p.read_bytes())["id"]: json.loads(p.read_bytes()) for p in sorted((root / split).glob("*.json"))}
    return out


def results_path(model: str, splits: list[str] | None) -> Path:
    return RES / (f"eval_{'+'.join(splits)}_{model}.json" if splits else f"eval_{model}.json")


STOP_AFTER_ERRORS = 3  # errors in a row that stop a batch: past that, more requests only burn quota


def _stop_reason(error: str | None, errors_in_row: int) -> str | None:
    if error and llm.DAILY_CAP in error:
        return "daily cap reached"
    if error and error.startswith("HTTP 402"):
        return "out of credit (HTTP 402)"
    if errors_in_row >= STOP_AFTER_ERRORS:
        return f"{errors_in_row} errors in a row"
    return None


# Assumed aggregate decode rate of one H100 serving Lightning at a full batch, for the pre-batch estimate only; the
# run prints the measured rate. GPU spend so far and its cap come from modal_eval.sh.
LOAD_TOKENS_PER_S = 2000


def _gpu_spend() -> tuple[float, float, float] | None:
    """(USD spent so far, USD per minute, USD cap) of the GPU serving this run, or None when no GPU is metered."""
    if "DECKFIX_GPU_START" not in os.environ:
        return None
    per_min = float(os.environ["DECKFIX_GPU_USD_PER_MIN"])
    return ((time.time() - float(os.environ["DECKFIX_GPU_START"])) / 60 * per_min, per_min,
            float(os.environ["DECKFIX_GPU_MAX_USD"]))


def _out_tokens(resp: dict) -> int:
    u = resp.get("usage") or {}
    return u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)


# A hosted batch stops before it starts when its estimate is over this, and as soon as its spend reaches it
API_MAX_USD = float(os.environ.get("DECKFIX_API_MAX_USD", "2"))


def _eval_hosted(model: str, cs: list[dict], done: dict, save) -> str | None:
    """One hosted model's cases, one request at a time. The first answer the API is paid for is the smoke: its cost
    times the cases still uncached is the estimate, and the batch stops there if that is over API_MAX_USD. Returns
    why it stopped early, or None."""
    errors_in_row, spent, smoked = 0, 0.0, False
    for i, c in enumerate(cs, 1):
        fresh = not (RAW / model / f"{c['id']}.json").exists()
        r = eval_case(model, c)  # sequential: a grading error stops the run after one call, not many
        done[c["id"]] = r
        save(model)
        cost = (r.get("cost_usd") or 0.0) if fresh else 0.0
        spent += cost
        status = ("API error " + r["api_error"][:150]) if r["api_error"] else ("valid" if r["valid"] else "not valid")
        print(f"  [{i}/{len(cs)}] {c['id']}: {status} (attempts {r.get('attempts')}, {_out_tokens(r)} out tokens, "
              f"${cost:.4f})", flush=True)
        errors_in_row = errors_in_row + 1 if r["api_error"] else 0
        stop = _stop_reason(r["api_error"], errors_in_row)
        if fresh and not r["api_error"] and not smoked:
            smoked = True
            left = sum(not (RAW / model / f"{x['id']}.json").exists() for x in cs[i:])
            total = spent + cost * left
            print(f"{model}: smoke cost ${cost:.4f} ({r['usage'].get('promptTokenCount', 0):,} in, {_out_tokens(r):,} "
                  f"out); estimate ${total:.2f} for {left} more cases (cap ${API_MAX_USD:.2f})", flush=True)
            if total > API_MAX_USD:
                stop = f"the estimate ${total:.2f} is over the ${API_MAX_USD:.2f} cap"
        if not stop and spent >= API_MAX_USD:
            stop = f"spend reached the ${API_MAX_USD:.2f} cap"
        if stop:
            print(f"{model}: {stop}, stopping. {len(cs) - i} cases left; ${spent:.4f} spent.", flush=True)
            return stop
    print(f"{model}: ${spent:.4f} spent on {len(cs)} cases", flush=True)
    return None


def _eval_concurrent(todo: dict[str, list[dict]], done: dict[str, dict], save, n: int) -> str | None:
    """Every model's cases on one self-hosted server, n requests in flight, graded by OPM in a process pool as
    answers arrive. One smoke request per model and a cost estimate come first; the batch stops on 3 errors in a
    row or when the GPU spend reaches its cap. Returns why it stopped early, or None."""
    def keep(r: dict) -> None:
        done[r["model"]][r["id"]] = r
        save(r["model"])
        status = ("API error " + r["api_error"][:120]) if r["api_error"] else ("valid" if r["valid"] else "not valid")
        print(f"  {r['model']} {r['id']}: {status}, {_out_tokens(r)} out tokens", flush=True)

    with ThreadPoolExecutor(n) as asker, ProcessPoolExecutor(os.cpu_count(),
                                                              mp_context=multiprocessing.get_context("spawn")) as grader:
        t0 = time.time()
        smoke = {m: asker.submit(ask, m, cs[0]) for m, cs in todo.items() if cs}
        resp = {m: f.result() for m, f in smoke.items()}
        tokens = 0
        for m, r in resp.items():
            print(f"{m}: smoke {todo[m][0]['id']}: error={r['error']} latency={r['latency']} s "
                  f"finish={r['usage'].get('finish_reason')} out tokens={_out_tokens(r)}", flush=True)
            if r["error"]:
                raise SystemExit(f"{m}: the smoke request failed; nothing else was asked")
            # cached answers cost nothing: only the cases still to ask count
            tokens += _out_tokens(r) * sum(not (RAW / m / f"{c['id']}.json").exists() for c in todo[m][1:])
        est_min = tokens / LOAD_TOKENS_PER_S / 60
        print(f"estimate: {tokens:,} more output tokens, about {est_min:.0f} GPU-minutes at an assumed "
              f"{LOAD_TOKENS_PER_S:,} tokens/s over {n} sequences", flush=True)
        spend = _gpu_spend()
        if spend:
            spent, per_min, cap = spend
            total = spent + est_min * per_min
            print(f"GPU: ${spent:.2f} so far, about ${total:.2f} at the end (cap ${cap:.2f})", flush=True)
            if total > cap:
                raise SystemExit(f"the estimate is over the ${cap:.2f} cap: stopping before the batch")
        graded = [grader.submit(grade_answer, m, todo[m][0], r) for m, r in resp.items()]

        # short answers first, so a stop at the cap loses the fewest cases
        order = sorted(resp, key=lambda m: _out_tokens(resp[m]))
        t1 = time.time()
        futs = {asker.submit(ask, m, c): (m, c) for m in order for c in todo[m][1:]}
        errors_in_row, fresh_tokens, stop = 0, 0, None
        for f in as_completed(futs):
            m, c = futs[f]
            r = f.result()
            errors_in_row = errors_in_row + 1 if r["error"] else 0
            fresh_tokens += 0 if r.get("cached") else _out_tokens(r)
            graded.append(grader.submit(grade_answer, m, c, r))
            spend = _gpu_spend()
            stop = _stop_reason(r["error"], errors_in_row) or (
                spend and spend[0] >= spend[2] and f"GPU spend reached the ${spend[2]:.2f} cap")
            if stop:
                for g in futs:
                    g.cancel()
                break
        asker.shutdown(wait=True)  # requests already running still return and are cached
        asked = time.time() - t1
        if os.environ.get("DECKFIX_ASKED"):  # tells modal_eval.sh the server is no longer needed
            Path(os.environ["DECKFIX_ASKED"]).touch()
        print(f"{'stopped: ' + stop if stop else 'all requests answered'}; batch took {asked:.0f} s, "
              f"{fresh_tokens / max(asked, 1):,.0f} output tokens/s measured; {time.time() - t0:.0f} s since the smoke",
              flush=True)
        for g in as_completed(graded):
            keep(g.result())
    return stop or None


def cmd_eval(models: list[str], splits: list[str] | None = None, concurrency: int = 1, resume: bool = False,
             ids: list[str] | None = None) -> None:
    """Ask each model about every case. With resume, only cases that hit an API error (or are missing) are re-asked.
    concurrency > 1 is for self-hosted routes only: hosted quotas and caps must stop a batch at once."""
    if concurrency > 1 and not all(llm.is_self_hosted(m) for m in models):
        raise SystemExit(f"--concurrency is for {llm.VLLM_PREFIX}* routes only; hosted routes run one at a time")
    sim.require_opm()  # grading needs the opm summary reader: fail before spending any API quota
    cases = load_cases(splits)
    if ids:
        missing = sorted(set(ids) - set(cases))
        if missing:
            raise SystemExit(f"no such case: {', '.join(missing)}")
        cases = {cid: cases[cid] for cid in ids}
    todo, done = {}, {}
    for model in models:
        path = results_path(model, splits)
        old = {r["id"]: r for r in json.loads(path.read_text())} if (resume and path.exists()) else {}
        todo[model] = [c for cid, c in cases.items() if cid not in old or old[cid]["api_error"]]
        done[model] = dict(old)
        if not todo[model]:
            print(f"{model}: nothing to ask")
            continue
        # preflight, no quota spent: grade a cached answer if there is one, else run a reference deck
        cached = [c for c in todo[model] if (RAW / model / f"{c['id']}.json").exists()]
        if cached:
            eval_case(model, cached[0])
        else:
            text, meta = case_base(todo[model][0])
            grade.reference(text, meta, sim.RUN_ROOT / "eval" / model / "_preflight")
        print(f"{model}: preflight ok; {len(todo[model])} cases to ask, settings {llm.request_settings(model)}",
              flush=True)

    def save(model: str) -> None:  # progress survives a crash or a stop
        # a fresh file swapped in: truncating one a Windows reader holds open fails on WSL with EINVAL
        path = results_path(model, splits)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps([done[model][cid] for cid in cases if cid in done[model]], indent=1))
        os.replace(tmp, path)
    stopped = None
    if concurrency > 1:
        stopped = _eval_concurrent({m: cs for m, cs in todo.items() if cs}, done, save, concurrency)
    else:
        for model, cs in todo.items():
            stopped = _eval_hosted(model, cs, done[model], save) or stopped
    for model in models:
        rows = [done[model][cid] for cid in cases if cid in done[model]]
        if rows:
            (split_report if splits else report)(model, rows, splits)
    if stopped:
        raise SystemExit(f"stopped early: {stopped}; `resume` asks only what is left")


def cmd_regrade(models: list[str], splits: list[str] | None = None, keep_runs: bool = False) -> None:
    """Re-score stored answers with the current harness (no API calls). keep_runs reuses each stored simulator grade,
    for a change to the scoring rules alone."""
    cases = load_cases(splits)
    for model in models:
        path = results_path(model, splits)
        old = json.loads(path.read_text())
        def redo(r):
            resp = dict(text=r["raw"], usage=r["usage"], latency=r["latency"], error=r["api_error"],
                        attempts=r.get("attempts"))
            if keep_runs:
                return score(model, cases[r["id"]], r["answer"], resp, r["grade"]) | {
                    k: r[k] for k in ("settings", "route", "cost_usd") if k in r}
            # settings, route and cost describe the request that was made, so they carry over unchanged
            kept = {k: r[k] for k in ("settings", "route", "cost_usd") if k in r}
            return score(model, cases[r["id"]], r["answer"], resp) | (kept or dict(settings=llm.request_settings(model)))
        with ThreadPoolExecutor(POOL) as ex:
            rows = list(ex.map(redo, old))
        path.write_text(json.dumps(rows, indent=1))
        (split_report if splits else report)(model, rows, splits)


def cmd_summary(models: list[str], splits: list[str]) -> None:
    """One JSON line per model: decks handled correctly (a faulty deck fixed, a healthy deck kept, each graded with
    OPM Flow) over every case of the splits, and the parts. A missing answer counts as wrong."""
    total = len(load_cases(splits))
    for model in models:
        rows = json.loads(results_path(model, splits).read_text())
        faulty = [r for r in rows if r["truth"] != "healthy"]
        healthy = [r for r in rows if r["truth"] == "healthy"]
        print(json.dumps(dict(model=model, splits=splits, settings=llm.request_settings(model),
                              score=round(sum(r["valid"] for r in rows) / total, 4),
                              correct=sum(r["valid"] for r in rows), cases=total, answered=len(rows),
                              faulty_fixed=sum(r["valid"] for r in faulty), faulty=len(faulty),
                              false_alarms=sum(r["false_alarm"] for r in healthy), healthy=len(healthy),
                              **{f"{s}_correct": sum(r["valid"] for r in rows if r["split"] == s) for s in splits})))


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


def _case_table(rows: list[dict]) -> list[str]:
    lines = ["| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        g = r["grade"]
        err = f"{g['ref_max_err']:.3f}" if g.get("ref_max_err") is not None else "-"
        diag = (r["answer"].get("diagnosis") or (r["api_error"] and "API error") or r["answer"].get("parse_error") or "")[:140].replace("|", "/")
        lines.append(f"| {r['id']} | {r['group']} | {r['truth']} | {r['answer'].get('fault_class')} | {r['answer'].get('verdict')} | "
                     f"{'yes' if r['valid'] else 'no'} | {'yes' if g['gate_runs'] else 'no'} | {err} | {diag} |")
    return lines


def _tokens(rows: list[dict]) -> str:
    return f"{sum(r['usage'].get('promptTokenCount', 0) for r in rows)}/{sum(_out_tokens(r) for r in rows)}"


def report(model: str, rows: list[dict], splits: list[str] | None = None) -> None:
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
             f"- Tokens in/out: {_tokens(ans)}", ""] + _case_table(rows)
    md = "\n".join(lines) + "\n"
    (RES / f"eval_{model}.md").write_text(md)
    print(md)


def split_report(model: str, rows: list[dict], splits: list[str]) -> None:
    """Per split: faulty decks fixed, healthy false alarms, class right, truncated and unparseable answers; then per
    group and per case."""
    ans = [r for r in rows if not r["api_error"]]
    settings = next((r["settings"] for r in rows if r.get("settings")), llm.request_settings(model))
    lines = [f"## {model} on {' + '.join(splits)}", "", f"- Request settings: `{json.dumps(settings)}`",
             f"- Answered: {len(ans)}/{len(rows)} (the rest hit API errors and are left out of every rate below)", "",
             "| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |",
             "|---|---|---|---|---|---|---|"]
    for s in splits:
        rs = [r for r in ans if r["split"] == s]
        faulty, healthy = [r for r in rs if r["truth"] != "healthy"], [r for r in rs if r["truth"] == "healthy"]
        lines.append(f"| {s} | {sum(r['valid'] for r in faulty)}/{len(faulty)} | "
                     f"{sum(r['false_alarm'] for r in healthy)}/{len(healthy)} | "
                     f"{sum(r['class_correct'] for r in faulty)}/{len(faulty)} | "
                     f"{sum(r['usage'].get('finish_reason') == 'length' for r in rs)} | "
                     f"{sum(bool(r['answer'].get('parse_error')) for r in rs)} | {_tokens(rs)} |")
    lines += ["", "| split | group | valid | class right |", "|---|---|---|---|"]
    for s in splits:
        for g in sorted({r["group"] for r in ans if r["split"] == s}):
            rs = [r for r in ans if r["split"] == s and r["group"] == g]
            lines.append(f"| {s} | {g} | {sum(r['valid'] for r in rs)}/{len(rs)} | {sum(r['class_correct'] for r in rs)}/{len(rs)} |")
    lines += [""] + _case_table(rows)
    md = "\n".join(lines) + "\n"
    results_path(model, splits).with_suffix(".md").write_text(md)
    print("\n".join(lines[:len(splits) + 8]))


def _eval_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="pilot.py eval|resume|regrade")
    p.add_argument("models", nargs="+")
    p.add_argument("--split", help="comma-separated dataset splits (test,hard); default: the 33 pilot cases")
    p.add_argument("--concurrency", type=int, default=1, help=f"requests in flight, {llm.VLLM_PREFIX}* routes only")
    p.add_argument("--ids", help="comma-separated case ids: ask only these (a plumbing check, not a reported number)")
    p.add_argument("--keep-runs", action="store_true",
                   help="regrade only: keep each answer's stored simulator grade and re-apply only the scoring rules")
    a = p.parse_args(argv)
    a.splits = a.split.split(",") if a.split else None
    return a


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sort":
        cmd_sort()
    elif cmd == "cases":
        cmd_cases()
    elif cmd in ("eval", "resume"):
        a = _eval_args(sys.argv[2:])
        cmd_eval(a.models, a.splits, a.concurrency, resume=cmd == "resume", ids=a.ids.split(",") if a.ids else None)
    elif cmd == "regrade":
        a = _eval_args(sys.argv[2:])
        cmd_regrade(a.models, a.splits, a.keep_runs)
    elif cmd == "summary":
        a = _eval_args(sys.argv[2:])
        cmd_summary(a.models, a.splits or ["test", "hard"])
    elif cmd == "check":
        cmd_check(sys.argv[2:])
    else:
        print(__doc__)
