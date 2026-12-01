"""Base decks: a seeded generator of small METRIC oil-water waterfloods, plus SPE1 (FIELD, 3-phase).

Each base deck comes with a brief: what an engineer knows before opening the deck
(fluid system, rock description, rough depth and pressure, well plan). The brief
never names a keyword or a value to change.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPM_TESTS = HERE.parent / "decks" / "opm-tests"


def _wrap(vals: list[str], per_line: int = 8, indent: str = "  ") -> str:
    lines = [indent + " ".join(vals[i:i + per_line]) for i in range(0, len(vals), per_line)]
    return "\n".join(lines)


def generate(seed: int) -> tuple[str, dict]:
    r = random.Random(seed)
    nx, ny, nz = r.randint(8, 14), r.randint(8, 14), r.randint(3, 5)
    dx, dy = r.choice([50, 60, 75, 80, 100]), r.choice([50, 60, 75, 80, 100])
    dz = [round(r.uniform(3, 8), 1) for _ in range(nz)]
    top = round(r.uniform(1500, 2500))
    H = sum(dz)
    phi = [round(r.uniform(0.16, 0.28), 3) for _ in range(nz)]
    kmin = r.choice([20, 30, 50, 80])
    kmax = r.choice([400, 600, 800, 1200])
    lo, hi = math.log10(kmin) + 0.3, math.log10(kmax) - 0.3
    perm: list[str] = []
    for k in range(nz):
        mu = r.uniform(lo, hi)
        for _ in range(nx * ny):
            v = 10 ** r.gauss(mu, 0.2)
            perm.append(f"{min(max(v, kmin), kmax):.1f}")
    kvkh = r.choice([0.05, 0.1, 0.2])

    rho_o = round(r.uniform(800, 880), 1)
    rho_w = round(r.uniform(1010, 1050), 1)
    api = 141.5 / (rho_o / 999.0) - 131.5
    datum = round(top + H / 2, 1)
    p_init = round(1.013 + datum * 0.0981 * rho_w / 1000 * r.uniform(1.0, 1.08), 1)
    owc = round(top + H * r.uniform(0.6, 0.85), 1)

    # producer completes the layers whose bottom is above the OWC (at least layer 1)
    depth, kprod = top, 1
    for k in range(nz):
        depth += dz[k]
        if depth < owc:
            kprod = k + 1

    swc, sor = round(r.uniform(0.15, 0.25), 2), round(r.uniform(0.15, 0.25), 2)
    nw, no = r.choice([2.0, 2.5, 3.0]), r.choice([2.0, 2.5, 3.0])
    krwmax = round(r.uniform(0.3, 0.6), 2)
    pcmax = round(r.uniform(0.3, 1.0), 2)
    swof = []
    n = 10
    for i in range(n + 1):
        sw = swc + (1 - swc - sor) * i / n
        s = min(max((sw - swc) / (1 - swc - sor), 0.0), 1.0)
        swof.append((sw, krwmax * s ** nw, max(1 - s, 0.0) ** no, pcmax * max(1 - (sw - swc) / (1 - swc), 0.0) ** 2))
    swof.append((1.0, 1.0, 0.0, 0.0))
    swof_txt = "\n".join(f"  {a:.4f} {b:.5f} {c:.5f} {d:.4f}" for a, b, c, d in swof) + " /"

    muo = round(r.uniform(0.8, 5.0), 2)
    muw = round(r.uniform(0.3, 0.6), 3)
    bo_ref = round(r.uniform(1.10, 1.30), 3)
    pvdo = []
    for p in [20, 50, 100, 150, 200, 250, 300, 400, 500]:
        bo = bo_ref * math.exp(-1.2e-4 * (p - p_init))
        mu = muo * (1 + 6e-4 * (p - p_init))
        pvdo.append(f"  {p} {bo:.4f} {mu:.4f}")
    pvdo_txt = "\n".join(pvdo) + " /"

    pv = nx * ny * dx * dy * sum(dz[k] * phi[k] for k in range(nz))
    days = 1826
    qinj = round(0.6 * pv / days / 1.02, 1)
    bhp_inj = round(p_init + 150, 1)
    bhp_prod = round(max(40.0, p_init - 100), 1)

    tsteps = [1, 4, 10, 15, 30, 30, 30, 60] + [90] * 18
    deck = f"""-- Generated oil-water waterflood case {seed}
RUNSPEC
TITLE
  Waterflood case {seed}
DIMENS
  {nx} {ny} {nz} /
OIL
WATER
METRIC
START
  1 'JAN' 2026 /
WELLDIMS
  2 {nz} 1 2 /
TABDIMS
/
EQLDIMS
/
UNIFOUT
GRID
INIT
DX
  {nx*ny*nz}*{dx} /
DY
  {nx*ny*nz}*{dy} /
DZ
  {' '.join(f'{nx*ny}*{d}' for d in dz)} /
BOX
  1 {nx} 1 {ny} 1 1 /
TOPS
  {nx*ny}*{top} /
ENDBOX
PORO
  {' '.join(f'{nx*ny}*{p}' for p in phi)} /
PERMX
{_wrap(perm)} /
COPY
  PERMX PERMY /
  PERMX PERMZ /
/
MULTIPLY
  PERMZ {kvkh} /
/
PROPS
SWOF
{swof_txt}
PVTW
  {p_init} 1.02 4.5E-5 {muw} 0 /
PVDO
{pvdo_txt}
DENSITY
  {rho_o} {rho_w} 0.9 /
ROCK
  {p_init} 5.0E-5 /
SOLUTION
EQUIL
  {datum} {p_init} {owc} 0 {round(top - 50, 1)} 0 /
SUMMARY
FOPR
SCHEDULE
WELSPECS
  'INJ' 'G1' 1 1 1* 'WATER' /
  'PROD' 'G1' {nx} {ny} 1* 'OIL' /
/
COMPDAT
  'INJ' 1 1 1 {nz} 'OPEN' 2* 0.2 /
  'PROD' {nx} {ny} 1 {kprod} 'OPEN' 2* 0.2 /
/
WCONINJE
  'INJ' 'WATER' 'OPEN' 'RATE' {qinj} 1* {bhp_inj} /
/
WCONPROD
  'PROD' 'OPEN' 'LRAT' 3* {qinj} 1* {bhp_prod} /
/
TSTEP
  {' '.join(str(t) for t in tsteps)} /
END
"""
    brief = (
        f"Oil-water waterflood of a dead-oil sandstone reservoir (no free gas). "
        f"Reservoir top about {top:,} m true vertical depth, {nz} layers, gross thickness about {H:.0f} m. "
        f"Porosity {min(phi):.2f} to {max(phi):.2f}; horizontal permeability roughly {kmin} to {kmax} mD; "
        f"vertical-to-horizontal permeability ratio about {kvkh}. "
        f"Medium oil of about {api:.0f} API; formation brine. "
        f"Normally pressured: about {p_init:.0f} bar at {datum:.0f} m. "
        f"Oil column with water below it: the oil-water contact lies in the lower part of the reservoir. "
        f"One water injector at grid corner (1,1) completed in all layers, one producer at the opposite corner "
        f"({nx},{ny}) completed above the contact; liquid-rate control, injection roughly balancing production; "
        f"5-year schedule."
    )
    meta = dict(base=f"gen{seed}", units="METRIC", phases="OW", nx=nx, ny=ny, nz=nz, top=top, H=H,
                owc=owc, datum=datum, p_init=p_init, kmin=kmin, kmax=kmax, rho_o=rho_o, rho_w=rho_w,
                muo=muo, muw=muw, brief=brief)
    return deck, meta


SPE1_BRIEF = (
    "Three-phase black-oil gas-injection pilot. Undersaturated oil initially; dissolved gas comes out of solution as "
    "pressure falls. Reservoir top about 8,325 ft, three layers (20, 30 and 50 ft thick), porosity 0.3, horizontal "
    "permeability roughly 50 to 500 mD. Initial pressure about 4,800 psia at 8,400 ft. The oil-water contact lies "
    "below the reservoir, so water is at connate saturation. Gas injector at grid corner (1,1) in the top layer, "
    "producer at the opposite corner (10,10) in the bottom layer, oil-rate controlled with a minimum bottom-hole "
    "pressure; 10-year schedule."
)


def spe1() -> tuple[str, dict]:
    text = (OPM_TESTS / "SPE1CASE2.DATA").read_text(encoding="utf-8")
    # strip comments and title so the deck is not trivially recognizable
    lines = [l for l in text.splitlines() if not l.lstrip().startswith("--")]
    text = "\n".join(lines).replace("SPE1 - CASE 2", "Gas injection pilot") + "\n"
    meta = dict(base="spe1", units="FIELD", phases="OWG", nx=10, ny=10, nz=3, top=8325, H=100, owc=8450,
                datum=8400, p_init=4800, kmin=50, kmax=500, brief=SPE1_BRIEF)
    return text, meta
