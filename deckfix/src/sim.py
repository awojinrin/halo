"""Run OPM Flow on a deck and collect status, log messages and summary vectors."""
from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path

import numpy as np

from deck import Deck

FLOW = os.environ.get("FLOW", "flow")
RUN_ROOT = Path(os.environ.get("RUN_ROOT", Path.home() / "halo-pilot" / "runs"))
MSG_RE = re.compile(r"^\s*(Error|Warning|Problem|Bug)\s*:", re.I)


def summary_section(phases: str, nx: int, ny: int, nz: int) -> str:
    vecs = ["FOPR", "FOPT", "FWPR", "FWPT", "FWIR", "FWIT", "FPR", "FOIP", "FWIP", "FWCT"]
    if "G" in phases:
        vecs += ["FGPR", "FGPT", "FGIR", "FGIT", "FGOR", "FGIP"]
    lines = vecs + ["WBHP\n/", "WOPR\n/", "WWPR\n/", "WWIR\n/"]
    if "G" in phases:
        lines += ["WGIR\n/", "WGPR\n/"]
    cols = [(1, 1), ((nx + 1) // 2, (ny + 1) // 2), (nx, ny)]
    cells = "\n".join(f"  {i} {j} {k} /" for i, j in cols for k in range(1, nz + 1))
    lines += [f"BPR\n{cells}\n/", f"BWSAT\n{cells}\n/"]
    if "G" in phases:
        lines += [f"BGSAT\n{cells}\n/"]
    return "\n".join(lines)


def with_summary(text: str, meta: dict) -> str:
    """Replace the SUMMARY section with the standard vector list the grader needs."""
    d = Deck.parse(text)
    out, skipping = [], False
    for b in d.blocks:
        if b.name == "SUMMARY":
            out.append(b)
            skipping = True
            continue
        if skipping and b.section == "SUMMARY":
            continue
        skipping = False
        out.append(b)
    d.blocks = out
    t = d.text()
    std = summary_section(meta["phases"], meta["nx"], meta["ny"], meta["nz"])
    return re.sub(r"(?m)^SUMMARY\s*$", "SUMMARY\n" + std, t, count=1)


def shutin(text: str, days: float = 365.0) -> str:
    """Same deck, no wells: if the initial state is in equilibrium nothing should move."""
    d = Deck.parse(text)
    keep = []
    for b in d.blocks:
        keep.append(b)
        if b.name == "SCHEDULE":
            break
    d.blocks = keep
    return d.text() + f"TSTEP\n  10*{days/10:g} /\nEND\n"


def run(text: str, workdir: Path, name: str = "CASE", timeout: int = 900) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / f"{name}.DATA").write_text(text, encoding="utf-8")
    cmd = [FLOW, f"{name}.DATA", "--output-dir=out", "--threads-per-process=1"]
    env = dict(os.environ, LC_ALL="C", OMP_NUM_THREADS="1")
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout, env=env)
        rc, stdout = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as ex:
        rc, stdout = "timeout", (ex.stdout or b"").decode(errors="replace") if isinstance(ex.stdout, bytes) else (ex.stdout or "")
    elapsed = time.time() - t0
    (workdir / "stdout.log").write_text(stdout, encoding="utf-8")
    prt = workdir / "out" / f"{name}.PRT"
    log = prt.read_text(encoding="utf-8", errors="replace") if prt.exists() else stdout
    return dict(rc=rc, elapsed=round(elapsed, 2), messages=messages(log + "\n" + stdout),
                summary=read_summary(workdir / "out" / f"{name}.SMSPEC"))


def messages(log: str, limit: int = 40) -> list[str]:
    lines = log.splitlines()
    out: list[str] = []
    for i, l in enumerate(lines):
        if MSG_RE.match(l):
            chunk = " ".join(x.strip() for x in lines[i:i + 3] if x.strip())
            chunk = re.sub(r"\s+", " ", chunk)[:400]
            if chunk not in out:
                out.append(chunk)
    return out[:limit]


def require_opm() -> None:
    try:
        import opm.io.ecl  # noqa: F401
    except ImportError as ex:
        raise SystemExit("The opm Python package is missing. Run the pilot with ~/.venvs/halo/bin/python "
                         "(see README).") from ex


def read_summary(smspec: Path) -> dict | None:
    if not smspec.exists():
        return None
    require_opm()  # a missing package is a setup error, not an unreadable summary
    try:
        from opm.io.ecl import ESmry
        s = ESmry(str(smspec))
        out = {k: np.asarray(s[k], dtype=float).tolist() for k in s.keys()}
        out.setdefault("TIME", np.asarray(s["TIME"], dtype=float).tolist())
        return out
    except Exception as ex:  # unreadable or empty summary
        return {"_error": [str(ex)]}
