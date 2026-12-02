"""Checklist rationales for SFT targets: built from ground truth, citing only what the prompt shows.

A rationale reads the run, then walks every check an engineer would run on the deck against the brief, in one fixed
order, each with its numbers and the comparison it makes, then names the class and the fix. It never says how the
fault was made. Every derived number (a ratio, difference, percentage or sum) is recorded with its inputs, so a test
can confirm each cited number.
"""
from __future__ import annotations

import json
import math
import random
import re
from dataclasses import dataclass, field

from deck import Deck, data_tokens, fmt, summarized
import llm

NUMBER_RE = re.compile(r"(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?")
# numbers a rationale may state without the prompt printing them: a unit-conversion magnitude ("1000 times below any
# oil") and the plausible viscosity ranges below
OIL_CP, BRINE_CP = (0.5, 1000.0), (0.2, 1.5)
CONSTANTS = {1000.0, *OIL_CP, *BRINE_CP}
CLOSE = 0.02  # relative agreement for "matches the brief"
DECLARATIONS = {"FIELD", "METRIC", "OIL", "WATER", "GAS"}  # renaming one is a declaration fault, not a typo


def numbers_in(text: str) -> list[float]:
    return [float(m.replace(",", "")) for m in NUMBER_RE.findall(text)]


@dataclass(frozen=True)
class Derived:
    """A number computed from prompt numbers: ratio (a/b), diff (|a-b|), pct (100|a-b|/b) or sum (of all of them)."""
    kind: str
    args: tuple[float, ...]
    text: str


def compute(kind: str, *args: float) -> float:
    if kind == "sum":
        return sum(args)
    a, b = args
    return {"ratio": lambda: a / b, "diff": lambda: abs(a - b), "pct": lambda: 100 * abs(a - b) / abs(b)}[kind]()


def show(v: float) -> str:
    """Three significant figures, never in exponent form."""
    if v == 0:
        return "0"
    digits = max(0, 2 - int(math.floor(math.log10(abs(v)))))
    return f"{round(v, digits):,.{digits}f}"


@dataclass
class View:
    """What the prompt shows about a case, as strings the prompt prints."""
    case: dict
    deck: Deck
    shown: str
    brief: dict[str, str]
    curves: list[dict[str, str]]
    derived: list[Derived] = field(default_factory=list)

    def d(self, kind: str, *nums: str) -> str:
        """A derived number from prompt numbers, recorded for the test."""
        args = tuple(float(x.replace(",", "")) for x in nums)
        text = show(compute(kind, *args))
        self.derived.append(Derived(kind, args, text))
        return text

    def tokens(self, kw: str, occurrence: int = 1) -> list[str] | None:
        if not self.deck.has(kw):
            return None
        return [t for t in data_tokens(self.deck.get(kw, occurrence).body) if t != "/"]

    def array(self, kw: str) -> dict[str, str] | None:
        """The summary line the prompt shows for a large array: n, min, mean, max and layer means."""
        m = re.search(rf"^{kw}\n  -- \[(\d+) values summarized: min (\S+), mean (\S+), max ([^;\]]+)(?:; layer means ([^\]]+))?\]",
                      self.shown, re.M)
        if not m:
            return None
        return dict(n=m.group(1), min=m.group(2), mean=m.group(3), max=m.group(4),
                    layers=m.group(5).split(", ") if m.group(5) else [])

    def declared_units(self) -> str:
        for u in ("FIELD", "METRIC"):
            if self.deck.has(u) and self.deck.get(u).section == "RUNSPEC":
                return u
        return "METRIC"


BRIEF_RE = {
    "top": r"Reservoir top about ([\d,]+) (m|ft)",
    "layers": r"(\d+) layers",
    "kmin": r"roughly (\d+) to \d+ mD", "kmax": r"roughly \d+ to (\d+) mD",
    "api": r"about (\d+) API",
    "p": r"about (\d+) (bar|psia) at", "datum": r"(?:bar|psia) at (\d+) (?:m|ft)",
    "swc": r"connate water saturation ([\d.]+)", "sor": r"residual oil saturation ([\d.]+)",
    "krw": r"water relative permeability ([\d.]+) at residual oil",
    "owc": r"contact at ([\d,]+\.\d) (?:m|ft)",
    "H": r"gross thickness about ([\d,]+) (?:m|ft)",
    "phimin": r"Porosity ([\d.]+) to", "phimax": r"Porosity [\d.]+ to ([\d.]+);",
}


def view(case: dict) -> View:
    brief = {k: m.group(1) for k, rx in BRIEF_RE.items() if (m := re.search(rx, case["brief"]))}
    m = re.search(BRIEF_RE["top"], case["brief"])
    brief["dl"] = m.group(2) if m else "m"
    brief["pl"] = "bar" if brief["dl"] == "m" else "psia"
    table = llm.curves_table(case["run"].get("summary"), case["phases"]).splitlines()
    curves = []
    if len(table) > 1:
        head = table[0].split()
        curves = [dict(zip(head, row.split())) for row in table[1:]]
    return View(case, Deck.parse(case["deck"]), summarized(case["deck"]), brief, curves)


def _f(s: str) -> float:
    return float(s.replace(",", ""))


def _near(a: str, b: str, tol: float = CLOSE) -> bool:
    return abs(_f(a) - _f(b)) <= tol * abs(_f(b))


# ------------------------------------------------------------------ checks
# Each check returns None (not applicable, or the deck can't show it), or (ok, phrasings). Phrasings are alternative
# sentences that cite the same evidence; the seed picks one.

def check_units(v: View):
    brief_units = "METRIC" if v.brief["dl"] == "m" else "FIELD"
    u = v.declared_units()
    tops, eq = v.array("TOPS"), v.tokens("EQUIL")
    if not tops or not eq or "top" not in v.brief:
        return None
    dl, pl = v.brief["dl"], v.brief["pl"]
    if u == brief_units:
        return True, [f"RUNSPEC declares {u}, and the brief works in {dl} and {pl}, so the unit system agrees.",
                      f"The deck is {u}, matching the brief's {dl} and {pl}.",
                      f"Units: {u} in RUNSPEC, {dl} and {pl} in the brief, consistent."]
    return False, [f"The brief gives depths in {dl} and pressures in {pl}, and the deck carries those numbers (TOPS "
                   f"{tops['min']}, datum pressure {eq[1]}), but RUNSPEC declares {u}.",
                   f"RUNSPEC says {u}, yet TOPS {tops['min']} and the EQUIL pressure {eq[1]} are the brief's {dl} and "
                   f"{pl} values ({v.brief['top']} {dl}, {v.brief.get('p')} {pl}): the values are {brief_units}.",
                   f"Declared units ({u}) disagree with the values: the top at {tops['min']} and pressure {eq[1]} match "
                   f"the brief only as {dl} and {pl}."]


def check_top(v: View):
    tops = v.array("TOPS")
    if not tops or "top" not in v.brief:
        return None
    dl, top = v.brief["dl"], v.brief["top"]
    if _near(tops["min"], top):
        return True, [f"TOPS {tops['min']} matches the brief's top of about {top} {dl}.",
                      f"The reservoir top in TOPS ({tops['min']}) agrees with the brief ({top} {dl})."]
    r = v.d("ratio", tops["min"], top)
    return False, [f"TOPS puts the top at {tops['min']}, but the brief says about {top} {dl}: {r} times the stated depth.",
                   f"The top depth is off: TOPS {tops['min']} against the brief's {top} {dl}, a factor of {r}, a unit slip."]


def check_pressure(v: View):
    eq = v.tokens("EQUIL")
    if not eq or "p" not in v.brief or len(eq) < 2:
        return None
    pl, p = v.brief["pl"], v.brief["p"]
    if _near(eq[1], p):
        return True, [f"EQUIL datum pressure {eq[1]} matches the brief's {p} {pl}.",
                      f"The datum pressure ({eq[1]}) is the brief's {p} {pl}."]
    r = v.d("ratio", eq[1], p)
    return False, [f"EQUIL gives a datum pressure of {eq[1]}, while the brief says about {p} {pl}: {r} times too "
                   f"{'high' if _f(eq[1]) > _f(p) else 'low'}, a unit slip.",
                   f"The datum pressure {eq[1]} is {r} times the brief's {p} {pl}, so it was entered in other units."]


def check_contact(v: View):
    eq = v.tokens("EQUIL")
    if not eq or "owc" not in v.brief or len(eq) < 3:
        return None
    dl, owc, x = v.brief["dl"], v.brief["owc"], eq[2]
    if _near(x, owc, 1e-4):
        return True, [f"The EQUIL contact {x} is the logged oil-water contact ({owc} {dl}).",
                      f"EQUIL places the contact at {x}, as the discovery-well log does ({owc} {dl})."]
    if _f(x) < 0:
        return False, [f"EQUIL puts the oil-water contact at {x}, a negative number, while the log puts it at "
                       f"{owc} {dl}: it was entered as an elevation, not a depth.",
                       f"The contact depth in EQUIL is {x}; depths are positive, and the logged contact is {owc} {dl}."]
    r = _f(x) / _f(owc)
    if abs(r - 3.28084) < 0.01 or abs(r - 0.3048) < 0.002:
        rs = v.d("ratio", x, owc)
        other = "feet" if r > 1 else "metres"
        return False, [f"EQUIL sets the contact at {x}, {rs} times the logged {owc} {dl}: it was entered in {other}.",
                       f"The contact in EQUIL ({x}) is the log's {owc} {dl} converted to {other}, a ratio of {rs}."]
    diff = v.d("diff", x, owc)
    dz = v.array("DZ")
    layer = next((m for m in (dz or {}).get("layers", []) if abs(_f(m) - _f(diff)) < 0.011), None)
    where = "above" if _f(x) < _f(owc) else "below"
    thick = f", exactly one layer's thickness (DZ layer mean {layer})" if layer else ""
    return False, [f"EQUIL puts the contact at {x}, {diff} {dl} {where} the logged {owc} {dl}{thick}.",
                   f"The contact is misplaced: {x} in EQUIL against {owc} {dl} on the log, {diff} {dl} {where} it{thick}."]


def check_perm(v: View):
    pk = v.array("PERMX")
    if not pk or "kmin" not in v.brief:
        return None
    lo, hi = v.brief["kmin"], v.brief["kmax"]
    if _f(lo) * 0.5 <= _f(pk["min"]) and _f(pk["max"]) <= _f(hi) * 1.5:
        return True, [f"PERMX spans {pk['min']} to {pk['max']} mD, inside the brief's {lo} to {hi} mD.",
                      f"Permeability fits the brief: PERMX {pk['min']} to {pk['max']} against {lo} to {hi} mD."]
    way = "high" if _f(pk["max"]) > _f(hi) else "low"
    return False, [f"PERMX runs from {pk['min']} to {pk['max']}, but the brief says roughly {lo} to {hi} mD: three "
                   f"orders of magnitude too {way}.",
                   f"PERMX ({pk['min']} to {pk['max']}) sits three orders of magnitude {'above' if way == 'high' else 'below'} "
                   f"the brief's {lo} to {hi} mD range, a darcy/millidarcy slip."]


def check_density(v: View):
    t = v.tokens("DENSITY")
    if not t or len(t) < 2 or v.case["deck"].count("\nDENSITY") == 0:
        return None
    o, w = t[0], t[1]
    metric = v.brief["dl"] == "m"
    plausible = (900 < _f(w) < 1200) if metric else (55 < _f(w) < 75)
    want = "kg/m3" if metric else "lb/ft3"
    if _f(o) > _f(w):
        api = v.brief.get("api", "")
        return False, [f"DENSITY puts oil at {o} and water at {w}, so the oil is heavier than the brine, yet the brief "
                       f"describes {api} API oil, lighter than water.",
                       f"Oil density {o} exceeds water density {w} in DENSITY; a {api} API oil floats on brine, so the "
                       f"two are swapped."]
    if not plausible:
        return False, [f"DENSITY lists oil {o} and water {w}, values that fit {'lb/ft3' if metric else 'kg/m3'}, "
                       f"not the {want} a {'METRIC' if metric else 'FIELD'} deck needs.",
                       f"The surface densities ({o} oil, {w} water) are in the wrong units for this deck, which "
                       f"needs {want}."]
    return True, [f"DENSITY has oil {o} below water {w}, as a {v.brief.get('api', '')} API oil should be.",
                  f"Densities are ordered correctly: oil {o}, water {w}."]


def check_injection(v: View):
    inj, prod = v.tokens("WCONINJE"), v.tokens("WCONPROD")
    if not inj or not prod or len(inj) < 5:
        return None
    q = inj[4]
    lrat = next((t for t in prod[3:] if NUMBER_RE.fullmatch(t)), None)
    if lrat is None:
        return None
    if _near(q, lrat):
        return True, [f"The injection rate {q} balances the producer's liquid rate {lrat}, as the brief says.",
                      f"WCONINJE injects {q}, the same as the producer's LRAT {lrat}."]
    r = v.d("ratio", q, lrat)
    return False, [f"WCONINJE injects {q} while the producer takes {lrat}: {r} times what balances production.",
                   f"The brief has injection roughly balancing production, but the rate is {q} against an LRAT of "
                   f"{lrat}, {r} times too much."]


def check_krw(v: View):
    rows = [l.replace("/", "").split() for l in (v.deck.get("SWOF").body if v.deck.has("SWOF") else []) if l.strip()]
    if not rows or "sor" not in v.brief or "krw" not in v.brief:
        return None
    sw = f"{1 - float(v.brief['sor']):.4f}"
    row = next((r for r in rows if r[0] == sw), None)
    if not row:
        return None
    k = v.brief["krw"]
    if abs(float(row[1]) - float(k)) <= 0.011:
        return True, [f"SWOF reaches krw {row[1]} at Sw {row[0]}, the core analysis's {k} at residual oil.",
                      f"The water relative permeability endpoint ({row[1]} at Sw {row[0]}) matches the core's {k}."]
    r = v.d("ratio", row[1], k)
    return False, [f"SWOF gives krw {row[1]} at Sw {row[0]}, the residual-oil point, but the core analysis says {k}: "
                   f"{r} times the measured endpoint.",
                   f"At residual oil (Sw {row[0]}) SWOF has krw {row[1]}, against {k} from core analysis."]


def check_rock(v: View):
    t = v.tokens("ROCK")
    if not t or len(t) < 2:
        return None
    if _f(t[1]) > 0:
        return True, [f"ROCK compressibility {t[1]} is positive.", f"Rock compressibility ({t[1]}) has the right sign."]
    return False, [f"ROCK gives a compressibility of {t[1]}: negative, which no rock has, and it destabilises the solver.",
                   f"The rock compressibility in ROCK is {t[1]}; it must be positive."]


def check_bo(v: View):
    rows = [l.replace("/", "").split() for l in (v.deck.get("PVDO").body if v.deck.has("PVDO") else []) if l.strip()]
    if len(rows) < 2:
        return None
    bo = [float(r[1]) for r in rows]
    if all(a > b for a, b in zip(bo, bo[1:])):
        return True, [f"PVDO's Bo falls from {rows[0][1]} to {rows[-1][1]} as pressure rises, as dead oil should.",
                      f"Bo in PVDO decreases with pressure ({rows[0][1]} to {rows[-1][1]})."]
    return False, [f"PVDO's Bo rises from {rows[0][1]} at {rows[0][0]} to {rows[-1][1]} at {rows[-1][0]}: an "
                   f"undersaturated oil shrinks under pressure, so the column is reversed.",
                   f"In PVDO the formation volume factor increases with pressure ({rows[0][1]} to {rows[-1][1]}), "
                   f"which is unphysical for dead oil."]


def check_viscosity(v: View):
    out = []
    rows = [l.replace("/", "").split() for l in (v.deck.get("PVDO").body if v.deck.has("PVDO") else []) if l.strip()]
    w = v.tokens("PVTW")
    if rows:
        mu = rows[0][2]
        if _f(mu) < 0.05:
            return False, [f"PVDO gives an oil viscosity of {mu} cP, 1000 times below any oil: it was entered in Pa.s.",
                           f"The oil viscosity column of PVDO starts at {mu} cP, a Pa.s value typed as cP."]
        if not OIL_CP[0] <= _f(mu) <= OIL_CP[1]:
            return False, [f"PVDO's oil viscosity {mu} cP lies outside the {fmt(OIL_CP[0])} to {fmt(OIL_CP[1])} cP "
                           f"of dead oils."]
        out.append(f"oil {mu} cP (dead oil runs {fmt(OIL_CP[0])} to {fmt(OIL_CP[1])} cP)")
    if w and len(w) >= 4:
        if _f(w[3]) < 0.05:
            return False, [f"PVTW gives a water viscosity of {w[3]} cP, 1000 times below any brine: it was entered "
                           f"in Pa.s.", f"The brine viscosity in PVTW is {w[3]} cP, a Pa.s value typed as cP."]
        if not BRINE_CP[0] <= _f(w[3]) <= BRINE_CP[1]:
            return False, [f"PVTW's water viscosity {w[3]} cP lies outside the {fmt(BRINE_CP[0])} to "
                           f"{fmt(BRINE_CP[1])} cP of brines."]
        out.append(f"water {w[3]} cP (brine runs {fmt(BRINE_CP[0])} to {fmt(BRINE_CP[1])} cP)")
    if not out:
        return None
    return True, [f"Viscosities are in range: {' and '.join(out)}.", f"Viscosity: {' and '.join(out)}, both plausible."]


def check_grid(v: View):
    dims = v.tokens("DIMENS")
    poro = v.array("PORO")
    comp = v.tokens("COMPDAT")
    if not dims or not poro:
        return None
    nx, ny, nz = dims[:3]
    if int(nx) * int(ny) * int(nz) != int(poro["n"]):
        return False, [f"DIMENS asks for {nz} layers of {nx} by {ny} cells, but PORO holds only {poro['n']} values, "
                       f"one layer short.", f"The grid arrays (PORO, {poro['n']} values) do not fill DIMENS "
                       f"{nx} {ny} {nz}; the brief says {v.brief.get('layers')} layers."]
    if comp:
        i = comp[comp.index("'PROD'") + 1] if "'PROD'" in comp else None
        if i is not None and int(i) > int(nx):
            return False, [f"COMPDAT completes PROD at I = {i}, outside the {nx}-cell grid; the brief puts the "
                           f"producer in the opposite corner.",
                           f"The producer's completion (I = {i}) lies past the last column (NX = {nx})."]
    at = ""
    if comp and "'PROD'" in comp:
        i, j = comp[comp.index("'PROD'") + 1:comp.index("'PROD'") + 3]
        at = f", and PROD completes at I {i}, J {j}, inside NX {nx} and NY {ny}"
    return True, [f"DIMENS {nx} {ny} {nz} makes {poro['n']} cells, the {poro['n']} values PORO holds{at}.",
                  f"Grid and wells agree: PORO has {poro['n']} values for DIMENS {nx} {ny} {nz}{at}."]


def check_structure(v: View):
    fix = v.case["truth"]["fix"]
    ren = next((e for e in fix if e["op"] == "rename" and e["keyword"] not in DECLARATIONS), None)
    if ren:
        return False, [f"{ren['keyword']} is not a deck keyword; it is {ren['new']} misspelt, so its data never load.",
                       f"The deck has an unknown keyword, {ren['keyword']}, a typo for {ren['new']}."]
    if v.deck.has("SWOF") and v.deck.get("SWOF").section == "GRID":
        return False, ["SWOF sits in the GRID section, among the grid arrays, instead of under PROPS.",
                       "The SWOF table is in GRID (after PORO); saturation tables belong in PROPS."]
    if v.deck.has("DENSITY") and "/" not in "".join(v.deck.get("DENSITY").body):
        return False, ["The DENSITY record has no closing slash, so the parser reads into the next keyword.",
                       "DENSITY's record is not terminated with a slash."]
    return True, ["Every keyword is spelled right and sits in its section, and each record closes with a slash.",
                  "Structure: known keywords, each in its section, every record closed."]


def check_phases(v: View):
    declared = [k for k in ("OIL", "WATER", "GAS") if v.deck.has(k) and v.deck.get(k).section == "RUNSPEC"]
    tables = " and ".join(k for k in ("SWOF", "PVTW") if v.deck.has(k))
    if declared == ["OIL", "WATER"]:
        return True, [f"RUNSPEC declares OIL and WATER, the two phases of the brief's oil-water waterflood and of "
                      f"its {tables} tables.", f"Phases: OIL and WATER in RUNSPEC, as the oil-water brief and the "
                      f"{tables} tables need."]
    if "GAS" in declared:
        return False, [f"RUNSPEC declares {' and '.join(declared)} but not WATER; the brief says there is no free gas, "
                       f"and the {tables} tables and the water injector need a water phase.",
                       f"The phases are wrong: RUNSPEC has {' and '.join(declared)}, the brief an oil-water waterflood "
                       f"with no free gas."]
    return False, [f"RUNSPEC declares only {' and '.join(declared) or 'no phase'}, yet the brief is an oil-water "
                   f"waterflood and the deck has {tables} tables and a water injector: WATER is missing.",
                   f"WATER is not declared in RUNSPEC, though {tables} and the injector describe water."]


def check_thickness(v: View):
    dz = v.array("DZ")
    if not dz or not dz["layers"] or "H" not in v.brief:
        return None
    dl, h = v.brief["dl"], v.brief["H"]
    total = v.d("sum", *dz["layers"])
    layers = ", ".join(dz["layers"])
    if _near(total, h, 0.1):
        return True, [f"DZ layer means {layers} add up to {total} {dl}, the brief's gross thickness of about {h} {dl}.",
                      f"Thickness: the DZ layers ({layers}) sum to {total}, against about {h} {dl} in the brief."]
    r = v.d("ratio", total, h)
    return False, [f"DZ layer means {layers} add up to {total} {dl}, but the brief gives a gross thickness of about "
                   f"{h} {dl}: {r} times too {'thick' if _f(total) > _f(h) else 'thin'}, a decimal slip.",
                   f"The layers are the wrong thickness: DZ sums to {total} against the brief's {h} {dl}, a factor "
                   f"of {r}."]


def check_porosity(v: View):
    phi = v.array("PORO")
    if not phi or "phimin" not in v.brief:
        return None
    lo, hi = v.brief["phimin"], v.brief["phimax"]
    if _f(lo) - 0.006 <= _f(phi["min"]) and _f(phi["max"]) <= _f(hi) + 0.006:
        return True, [f"PORO runs {phi['min']} to {phi['max']}, inside the brief's {lo} to {hi}.",
                      f"Porosity fits the brief: PORO {phi['min']} to {phi['max']} against {lo} to {hi}."]
    r = v.d("ratio", phi["max"], hi)
    if _f(phi["max"]) > 1:
        return False, [f"PORO runs {phi['min']} to {phi['max']}, but porosity is a fraction and the brief gives {lo} "
                       f"to {hi}: {r} times too high, so it was entered in percent.",
                       f"PORO values {phi['min']} to {phi['max']} exceed 1, {r} times the brief's maximum of {hi}: "
                       f"percent typed as a fraction."]
    return False, [f"PORO runs {phi['min']} to {phi['max']}, while the brief gives {lo} to {hi}: {r} times the "
                   f"stated maximum, a decimal slip.",
                   f"Porosity is too low: PORO {phi['min']} to {phi['max']} against the brief's {lo} to {hi}, a factor "
                   f"of {r}."]


def check_producer(v: View):
    prod = v.tokens("WCONPROD")
    if not prod or "p" not in v.brief or not NUMBER_RE.fullmatch(prod[-1]):
        return None
    bhp, p, pl = prod[-1], v.brief["p"], v.brief["pl"]
    if _f(bhp) < _f(p):
        return True, [f"WCONPROD limits PROD's bottom-hole pressure to {bhp}, below the brief's initial {p} {pl}, so "
                      f"it can flow.", f"The producer's BHP limit {bhp} sits under the initial pressure of about "
                      f"{p} {pl}."]
    d = v.d("diff", bhp, p)
    return False, [f"WCONPROD sets PROD's minimum bottom-hole pressure to {bhp}, {d} {pl} above the brief's initial "
                   f"pressure of about {p} {pl}, so the well cannot flow.",
                   f"The producer's BHP limit {bhp} exceeds the initial reservoir pressure ({p} {pl}) by {d} {pl}: "
                   f"PROD cannot draw the reservoir down."]


CHECKS = dict(  # the checklist, in the order every rationale walks it
    structure=check_structure, phases=check_phases, units=check_units, grid=check_grid, top=check_top,
    thickness=check_thickness, porosity=check_porosity, perm=check_perm, krw=check_krw, viscosity=check_viscosity,
    bo=check_bo, density=check_density, rock=check_rock, pressure=check_pressure, contact=check_contact,
    injection=check_injection, producer=check_producer)
FAILS = {  # truth variant -> the check that must fail on its deck
    "unit_swap": "units", "perm_div1000": "perm", "perm_x1000": "perm", "density_swap": "density",
    "owc_wrong_unit": "contact", "owc_elevation": "contact", "owc_layer_up": "contact", "owc_layer_down": "contact",
    "neg_rock_compressibility": "rock", "inj_rate_x1000": "injection", "bo_increasing": "bo",
    "section": "structure", "slash": "structure", "typo": "structure",
    "dimens_mismatch": "grid", "completion_outside": "grid", "oil_visc_pas": "viscosity", "water_visc_pas": "viscosity",
    "equil_pressure_unit": "pressure", "density_unit": "density", "tops_unit": "top", "inj_rate_unit": "injection",
    "krw_endpoint_half": "krw",
    "poro_percent": "porosity", "poro_div10": "porosity", "prod_bhp_above_initial": "producer",
    "prod_bhp_x10": "producer", "dz_x10": "thickness", "dz_div10": "thickness",
    "water_missing": "phases", "gas_for_water": "phases",
}


# ------------------------------------------------------------------ run evidence and the fix

def run_sentence(v: View, rng: random.Random) -> str:
    run, c = v.case["run"], v.curves
    days, planned = f"{run['days']:.0f}", f"{run['planned_days']:.0f}"
    if v.case["mode"] == "repair":
        err = next((m for m in run["messages"] if m.lower().startswith(("error", "problem"))), None)
        quote = f' The log says "{_clip(err)}".' if err else ""
        return rng.choice([f"The run stops at day {days} of {planned} (exit status {run['rc']}).",
                           f"Exit status {run['rc']}, {days} of {planned} days simulated."]) + quote
    if not c:
        return f"The run completes all {planned} days."
    a, z = c[0], c[-1]
    wct = "FWCT" if "FWCT" in a else None
    pl = v.brief["pl"]
    if a["FPR"] == z["FPR"]:
        s = rng.choice([f"The run completes {days} days with FPR flat at {a['FPR']} {pl}",
                        f"Over {days} days FPR stays at {a['FPR']} {pl}"])
    else:
        verb = "rises" if _f(z["FPR"]) > _f(a["FPR"]) else "falls"
        s = rng.choice([f"The run completes {days} days; FPR {verb} from {a['FPR']} {pl} on day {a['day']} to "
                        f"{z['FPR']} on day {z['day']}", f"Over {days} days FPR {verb} from {a['FPR']} to {z['FPR']} {pl}"])
    if not wct:
        return s + "."
    if a[wct] == z[wct]:
        return s + rng.choice([f", and the water cut stays at {a[wct]}.", f", with FWCT constant at {a[wct]}."])
    return s + rng.choice([f", and the water cut goes from {a[wct]} to {z[wct]}.", f", while FWCT moves from {a[wct]} to {z[wct]}."])


def _clip(msg: str, n: int = 90) -> str:
    msg = " ".join(msg.split())
    return msg if len(msg) <= n else msg[:n].rsplit(" ", 1)[0] + " ..."


def fix_phrase(v: View, edits: list[dict]) -> str:
    out = []
    i = 0
    while i < len(edits):
        e = edits[i]
        nxt = edits[i + 1] if i + 1 < len(edits) else None
        if e["op"] == "delete" and nxt and nxt["op"] == "insert" and nxt["keyword"] == e["keyword"]:
            out.append(f"move {e['keyword']} to just after {nxt['after']}")
            i += 2
            continue
        if e["op"] == "rename":
            out.append(f"rename {e['keyword']} to {e['new']}")
        elif e["op"] == "scale":
            col = f" column {e['column']}" if e.get("column") else ""
            out.append(f"scale {e['keyword']}{col} by {fmt(e['factor'])}")
        elif e["op"] == "replace":
            old = v.tokens(e["keyword"]) or []
            new = [t for t in data_tokens(e["body"].splitlines()) if t != "/"]
            changed = [(a, b) for a, b in zip(old, new) if a != b]
            if old == new:
                out.append(f"close the {e['keyword']} record with a slash")
            elif len(old) == len(new) and len(changed) <= 2:
                out.append(f"rewrite {e['keyword']}, setting " + " and ".join(f"{a} to {b}" for a, b in changed))
            else:
                out.append(f"rewrite the {e['keyword']} data with the corrected values")
        else:
            out.append(f"{e['op']} {e['keyword']}")
        i += 1
    return " and ".join(out)


OPENERS = ["", "Checking the run, then every part of the deck against the brief.", "Run first, then the checklist.",
           "Reading the run and then the deck against the brief, check by check."]
FAULTY_CLOSE = ["So the deck is faulty ({cls}). Fix: {fix}.", "Conclusion: {cls}. The smallest fix is to {fix}.",
                "This is a {cls} fault; the fix is to {fix}.",
                "Verdict: faulty, {cls}. To fix it, {fix}.", "Class {cls}: {fix}."]
HEALTHY_CLOSE = ["Nothing contradicts the brief, so the deck is healthy and needs no edits.",
                 "Every check agrees with the brief: healthy, no edits.",
                 "The deck matches the engineer's intent; verdict healthy, no edits.",
                 "No fault found, so I return no edits.", "All consistent: the deck is healthy."]


def build(case: dict) -> tuple[str, list[Derived]]:
    """The rationale for a case's ground-truth answer, and the derived numbers it cites."""
    v = view(case)
    rng = random.Random(f"rationale-{case['id']}")
    results = {name: fn(v) for name, fn in CHECKS.items()}
    variants = [] if case["truth"]["cls"] == 0 else case["truth"]["variant"].split("+")
    failing = [FAILS[x] for x in variants]
    for name in failing:
        r = results[name]
        if r is None or r[0]:
            raise ValueError(f"{case['id']}: check {name} does not show the {case['truth']['variant']} fault")
    stray = [n for n, r in results.items() if r and not r[0] and n not in failing]
    if stray:
        raise ValueError(f"{case['id']}: checks {stray} fail on a deck whose faults are {variants}")
    parts = [rng.choice(OPENERS), run_sentence(v, rng)]
    parts += [rng.choice(r[1]) for r in results.values() if r]
    if not failing:
        parts.append(rng.choice(HEALTHY_CLOSE))
    else:
        names = case["truth"]["name"]
        cls = " and ".join(names) if isinstance(names, list) else names
        parts.append(rng.choice(FAULTY_CLOSE).format(cls=cls, fix=fix_phrase(v, case["truth"]["fix"])))
    text = " ".join(p for p in parts if p)
    return text, v.derived


def target(case: dict, with_rationale: bool) -> str:
    """The SFT answer: the case's ground-truth JSON, with the rationale as its first key when asked."""
    ans = json.loads(case["target"])
    if with_rationale:
        ans = {"rationale": build(case)[0]} | ans
    return json.dumps(ans)
