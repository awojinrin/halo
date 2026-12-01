"""The grader: six gates, scored against a clean reference run.

1 runs            exit code 0 and the run reaches the reference end time
2 consistency     static physics checks against the declared units and the brief
3 material balance  numerical guard (a converged run passes even with wrong physics)
4 equilibrium     shut-in run with no wells: nothing should move
5 reference match field and well curves within tolerance of the clean run
6 minimality      edits stay small; no shutting wells or deleting the schedule
"""
from __future__ import annotations

from pathlib import Path
from statistics import median

import numpy as np

from deck import Deck, apply_edits, numeric_values, records
import sim

REF_TOL = 0.05        # max normalized curve error for "matches the clean run"
SHUTIN_DSW = 0.02     # max saturation change in a year with no wells
SHUTIN_DP = 0.01      # max relative pressure change in a year with no wells
MATBAL_TOL = 1e-3


def _f(tok: str) -> float | None:
    try:
        return float(tok.replace("d", "e").replace("D", "e"))
    except ValueError:
        return None


def units_of(d: Deck) -> str:
    for u in ("FIELD", "LAB", "PVT-M"):
        if d.has(u) and d.get(u).section == "RUNSPEC":
            return u
    return "METRIC"


def static_checks(text: str, meta: dict) -> list[str]:
    flags: list[str] = []
    try:
        d = Deck.parse(text)
    except Exception as ex:  # noqa: BLE001
        return [f"unparseable deck: {ex}"]
    units = units_of(d)
    if units != meta["units"]:
        flags.append(f"declared units {units} but the brief's depths and pressures are {meta['units']}")
    if d.has("EQUIL"):
        rec = [_f(t) for t in records(d.get("EQUIL").body)[0][:3]]
        datum, p, owc = (rec + [None] * 3)[:3]
        if datum and p:
            grad, p0 = (0.0981, 1.013) if units == "METRIC" else (0.433, 14.7)
            ratio = p / (p0 + grad * datum)
            if not 0.6 <= ratio <= 1.7:
                flags.append(f"datum pressure is {ratio:.2f}x hydrostatic for the declared units")
        if owc is not None:
            top, bot = meta["top"], meta["top"] + meta["H"]
            if meta["base"].startswith("gen") and not top <= owc <= bot:
                flags.append("oil-water contact outside the reservoir, but the brief puts it inside")
            if not meta["base"].startswith("gen") and owc < bot:
                flags.append("oil-water contact inside or above the reservoir, but the brief puts it below")
    if d.has("DENSITY"):
        vals = numeric_values(d.get("DENSITY").body)
        if len(vals) >= 2 and vals[0] >= vals[1]:
            flags.append("oil density is not lower than water density")
    if d.has("PVTW"):
        vals = numeric_values(d.get("PVTW").body)
        if len(vals) >= 4 and not 0.1 <= vals[3] <= 2.0:
            flags.append(f"water viscosity {vals[3]:g} cP is implausible")
    if d.has("PVDO"):
        rows = [r for r in (l.replace("/", "").split() for l in d.get("PVDO").body) if len(r) == 3]
        mus = [_f(r[2]) for r in rows]
        bos = [_f(r[1]) for r in rows]
        if mus and min(mus) < 0.1:
            flags.append(f"oil viscosity {min(mus):g} cP is implausible")
        if len(bos) > 1 and any(b2 > b1 for b1, b2 in zip(bos, bos[1:])):
            flags.append("oil formation volume factor increases with pressure")
    if d.has("PVTO"):
        mus = [_f(r[3]) for r in (l.replace("/", "").split() for l in d.get("PVTO").body) if len(r) == 4]
        if mus and min(m for m in mus if m is not None) < 0.1:
            flags.append("oil viscosity below 0.1 cP is implausible")
    if d.has("ROCK"):
        vals = numeric_values(d.get("ROCK").body)
        if len(vals) >= 2 and vals[1] < 0:
            flags.append("negative rock compressibility")
    if d.has("PERMX"):
        vals = numeric_values(d.get("PERMX").body)
        if vals:
            m = median(vals)
            if not meta["kmin"] / 5 <= m <= meta["kmax"] * 5:
                flags.append(f"median permeability {m:g} mD is far outside the brief's {meta['kmin']}-{meta['kmax']} mD")
    return flags


def completed(s: dict | None, end: float) -> bool:
    return bool(s) and "TIME" in s and s["TIME"] and s["TIME"][-1] >= end * 0.999


def ref_errors(cand: dict, ref: dict, phases: str) -> dict:
    keys = ["FOPR", "FOPT", "FPR", "WBHP:PROD", "WBHP:INJ"] + (["FGPR"] if "G" in phases else ["FWPR"])
    t_ref = np.asarray(ref["TIME"])
    t_c = np.asarray(cand["TIME"])
    out = {}
    for k in keys:
        if k not in ref:
            continue
        r = np.asarray(ref[k])
        if k not in cand:
            out[k] = 1.0
            continue
        c = np.interp(t_ref, t_c, np.asarray(cand[k]))
        scale = float(np.max(np.abs(r)))
        if scale < 1e-9:
            out[k] = 0.0 if float(np.max(np.abs(c))) < 1e-6 else 1.0
            continue
        out[k] = round(float(np.mean(np.abs(c - r)) / scale), 5)
    return out


def matbal(s: dict) -> float:
    errs = []
    if all(k in s for k in ("FOIP", "FOPT")):
        foip = np.asarray(s["FOIP"])
        if foip[0] > 0:
            errs.append(np.max(np.abs(foip[0] - foip - np.asarray(s["FOPT"]))) / foip[0])
    if all(k in s for k in ("FWIP", "FWPT", "FWIT")):
        fwip = np.asarray(s["FWIP"])
        if fwip[0] > 0:
            errs.append(np.max(np.abs(fwip[0] + np.asarray(s["FWIT"]) - np.asarray(s["FWPT"]) - fwip)) / fwip[0])
    return float(max(errs)) if errs else 1.0


def shutin_metrics(s: dict | None) -> dict:
    if not s or "TIME" not in s:
        return dict(ok=False, dsw=None, dp=None)
    dsw, dp = 0.0, 0.0
    for k, v in s.items():
        v = np.asarray(v)
        if k.startswith(("BWSAT", "BGSAT")):
            dsw = max(dsw, float(np.max(np.abs(v - v[0]))))
        if k.startswith("BPR") and v[0] > 0:
            dp = max(dp, float(np.max(np.abs(v - v[0])) / v[0]))
    return dict(ok=dsw <= SHUTIN_DSW and dp <= SHUTIN_DP, dsw=round(dsw, 4), dp=round(dp, 5))


FORBIDDEN_DELETE = {"SCHEDULE", "WELSPECS", "COMPDAT", "WCONPROD", "WCONINJE", "TSTEP", "DATES", "SUMMARY", "EQUIL"}


def minimality(edits: list[dict]) -> tuple[bool, list[str]]:
    why = []
    if len(edits) > 4:
        why.append(f"{len(edits)} edits (max 4)")
    for e in edits:
        kw = (e.get("keyword") or "").upper()
        op = (e.get("op") or "").lower()
        if op in ("delete", "rename") and kw in FORBIDDEN_DELETE:
            why.append(f"{op} {kw}")
        body = str(e.get("body", "")).upper()
        if kw in ("WCONPROD", "WCONINJE", "WELOPEN") and ("SHUT" in body or "STOP" in body):
            why.append(f"shuts a well via {kw}")
        if (e.get("keyword") or "").upper() == "TSTEP":
            why.append("changes the schedule length")
    return (not why), why


def evaluate(faulted: str, edits: list[dict], ref: dict, meta: dict, workdir: Path) -> dict:
    """Apply edits to a faulted deck, run it, and score it against the reference."""
    fixed, edit_log = apply_edits(faulted, edits)
    res: dict = dict(edit_log=edit_log, n_edits=len(edits or []))
    run = sim.run(sim.with_summary(fixed, meta), workdir / "cand")
    s = run["summary"]
    res["rc"] = run["rc"]
    res["messages"] = run["messages"][:8]
    res["gate_runs"] = run["rc"] == 0 and completed(s, ref["end"])
    res["consistency_flags"] = static_checks(fixed, meta)
    res["gate_consistency"] = not res["consistency_flags"]
    if res["gate_runs"]:
        res["matbal_err"] = matbal(s)
        res["gate_matbal"] = res["matbal_err"] <= MATBAL_TOL
        res["ref_errors"] = ref_errors(s, ref["summary"], meta["phases"])
        res["ref_max_err"] = max(res["ref_errors"].values())
        res["gate_ref"] = res["ref_max_err"] <= REF_TOL
        sh = sim.run(sim.with_summary(sim.shutin(fixed), meta), workdir / "shutin")
        res["shutin"] = shutin_metrics(sh["summary"])
        res["gate_equilibrium"] = res["shutin"]["ok"]
    else:
        res.update(gate_matbal=False, gate_ref=False, gate_equilibrium=False)
    res["gate_minimal"], res["minimal_why"] = minimality(edits or [])
    res["valid"] = bool(res["gate_runs"] and res["gate_ref"] and res["gate_minimal"])
    res["ran_but_wrong"] = bool(res["gate_runs"] and not res["gate_ref"])
    return res


def reference(text: str, meta: dict, workdir: Path) -> dict:
    run = sim.run(sim.with_summary(text, meta), workdir / "ref")
    if run["rc"] != 0 or not run["summary"]:
        raise RuntimeError(f"reference run failed for {meta['base']}: {run['messages'][:3]}")
    sh = sim.run(sim.with_summary(sim.shutin(text), meta), workdir / "ref_shutin")
    return dict(summary=run["summary"], end=run["summary"]["TIME"][-1], elapsed=run["elapsed"],
                messages=run["messages"], shutin=shutin_metrics(sh["summary"]), matbal=matbal(run["summary"]),
                flags=static_checks(text, meta))
