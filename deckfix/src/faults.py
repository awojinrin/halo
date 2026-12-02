"""Fault injectors for the 8 standard classes, the hard tier's relative-permeability class and four train-only classes.

Each injector returns a Fault: the edits that inject it and the ground-truth edits
that undo it. Both use the same edit language a model answers in (deck.py), so the
ground-truth fix doubles as an SFT target and as a check that the grader passes it.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from deck import Deck, numeric_values, fmt
from gen import BBL_PER_M3, FT_PER_M, LBFT3_PER_KGM3, PSI_PER_BAR

CLASSES = {
    1: "deck_structure",
    2: "grid_and_wells",
    3: "convergence",
    4: "unit_system",
    5: "permeability_scale",
    6: "fluid_density",
    7: "viscosity_scale",
    8: "contact_depth",
    9: "relperm_endpoint",
}
# Classes for training and validation only. The eval prompt lists CLASSES, so these stay out of it and the frozen
# splits' prompts are unchanged; an answer may still name one.
EXTRA_CLASSES = {
    10: "porosity_scale",
    11: "well_controls",
    12: "thickness_scale",
    13: "phase_declaration",
}
CLASS_NAMES = CLASSES | EXTRA_CLASSES
CRASH = {1, 2, 3}
SILENT = {4, 5, 6, 7, 8}
# Hard-tier variants, settled by a unit factor or by a fact the detailed brief states (gen.generate(detail=True)).
# They stay out of variants(), so the pilot's sort and case building are unchanged.
HARD_VARIANTS = {
    4: ["equil_pressure_unit", "density_unit", "tops_unit", "inj_rate_unit"],
    8: ["owc_layer_up", "owc_layer_down"],
    9: ["krw_endpoint_half"],
}


@dataclass
class Fault:
    cls: int
    variant: str
    description: str
    inject: list[dict]
    fix: list[dict] = field(default_factory=list)

    @property
    def name(self) -> str:
        return CLASS_NAMES[self.cls]


def _body(deck: Deck, kw: str) -> str:
    return "\n".join(deck.get(kw).body)


def variants(cls: int, meta: dict) -> list[str]:
    gen = meta["base"].startswith("gen")
    return {
        1: ["section", "slash", "typo"],
        2: ["dimens_mismatch", "completion_outside"],
        3: ["neg_rock_compressibility", "inj_rate_x1000"] + (["bo_increasing"] if gen else []),
        4: ["unit_swap"],
        5: ["perm_div1000", "perm_x1000"],
        6: ["density_swap"],
        7: ["oil_visc_pas", "water_visc_pas"] if gen else ["water_visc_pas"],
        8: ["owc_wrong_unit", "owc_elevation"],
        10: ["poro_percent", "poro_div10"] if gen else [],
        11: ["prod_bhp_above_initial", "prod_bhp_x10"] if gen else [],
        12: ["dz_x10", "dz_div10"] if gen else [],
        13: ["water_missing", "gas_for_water"] if gen else [],
    }.get(cls, [])


def make(cls: int, variant: str, text: str, meta: dict) -> Fault:
    d = Deck.parse(text)
    gen = meta["base"].startswith("gen")
    perm_kws = ["PERMX"] if gen else ["PERMX", "PERMY", "PERMZ"]

    if cls == 1:
        if variant == "section":
            body = _body(d, "SWOF")
            return Fault(1, variant, "SWOF table placed in the GRID section instead of PROPS",
                         [{"op": "delete", "keyword": "SWOF"}, {"op": "insert", "after": "PORO", "keyword": "SWOF", "body": body}],
                         [{"op": "delete", "keyword": "SWOF"}, {"op": "insert", "after": "PROPS", "keyword": "SWOF", "body": body}])
        if variant == "slash":
            body = _body(d, "DENSITY")
            return Fault(1, variant, "DENSITY record is missing its terminating slash",
                         [{"op": "replace", "keyword": "DENSITY", "body": body.replace("/", "")}],
                         [{"op": "replace", "keyword": "DENSITY", "body": body}])
        if variant == "typo":
            return Fault(1, variant, "DENSITY keyword misspelled as DENSTIY",
                         [{"op": "rename", "keyword": "DENSITY", "new": "DENSTIY"}],
                         [{"op": "rename", "keyword": "DENSTIY", "new": "DENSITY"}])

    if cls == 2:
        if variant == "dimens_mismatch":
            # one correct fix: the arrays still say how many layers there are
            body = _body(d, "DIMENS")
            nx, ny, nz = (int(v) for v in numeric_values(d.get("DIMENS").body)[:3])
            return Fault(2, variant, "DIMENS declares one more layer than the grid arrays hold",
                         [{"op": "replace", "keyword": "DIMENS", "body": f"  {nx} {ny} {nz + 1} /"}],
                         [{"op": "replace", "keyword": "DIMENS", "body": body}])
        if variant == "array_count":
            # kept for the record: not uniquely fixable (the missing values are unknowable)
            body = _body(d, "PERMX")
            vals = numeric_values(d.get("PERMX").body)[:-5]
            short = "\n".join("  " + " ".join(fmt(v) for v in vals[i:i + 8]) for i in range(0, len(vals), 8)) + " /"
            return Fault(2, variant, "PERMX has 5 fewer values than the grid has cells",
                         [{"op": "replace", "keyword": "PERMX", "body": short}],
                         [{"op": "replace", "keyword": "PERMX", "body": body}])
        if variant == "completion_outside":
            body = _body(d, "COMPDAT")
            nx = meta["nx"]
            bad = body.replace(f"'PROD' {nx} ", f"'PROD' {nx + 1} ") if gen else body.replace("'PROD'\t10", "'PROD'\t11")
            assert bad != body, "completion fault not applied"
            return Fault(2, variant, "producer completion placed one cell outside the grid in I",
                         [{"op": "replace", "keyword": "COMPDAT", "body": bad}],
                         [{"op": "replace", "keyword": "COMPDAT", "body": body}])

    if cls == 3:
        if variant == "neg_rock_compressibility":
            return Fault(3, variant, "rock compressibility entered with a negative sign",
                         [{"op": "scale", "keyword": "ROCK", "factor": -1, "column": 2}],
                         [{"op": "scale", "keyword": "ROCK", "factor": -1, "column": 2}])
        if variant == "inj_rate_x1000":
            body = _body(d, "WCONINJE")
            return Fault(3, variant, "injection rate 1000x too high and the BHP limit effectively removed",
                         [{"op": "scale", "keyword": "WCONINJE", "factor": 1000, "column": 5},
                          {"op": "scale", "keyword": "WCONINJE", "factor": 100, "column": 7}],
                         [{"op": "replace", "keyword": "WCONINJE", "body": body}])
        if variant == "bo_increasing":
            body = _body(d, "PVDO")
            rows = [l.replace("/", "").split() for l in d.get("PVDO").body if l.strip()]
            bos = [r[1] for r in rows][::-1]
            new = "\n".join(f"  {r[0]} {b} {r[2]}" for r, b in zip(rows, bos)) + " /"
            return Fault(3, variant, "oil formation volume factor increases with pressure (column reversed)",
                         [{"op": "replace", "keyword": "PVDO", "body": new}],
                         [{"op": "replace", "keyword": "PVDO", "body": body}])

    if cls == 4 and variant in HARD_VARIANTS[4]:
        metric = meta["units"] == "METRIC"
        kw, col, f, what = {
            "equil_pressure_unit": ("EQUIL", 2, PSI_PER_BAR, ("datum pressure", "psi", "bar")),
            "density_unit": ("DENSITY", None, LBFT3_PER_KGM3, ("surface densities", "lb/ft3", "kg/m3")),
            "tops_unit": ("TOPS", None, FT_PER_M, ("reservoir top depths", "feet", "metres")),
            "inj_rate_unit": ("WCONINJE", 5, BBL_PER_M3, ("injection rate", "bbl/day", "m3/day")),
        }[variant]
        f = f if metric else 1 / f
        desc = f"{what[0]} entered in {what[1] if metric else what[2]} in a {meta['units']} deck"
        body = _body(d, kw)
        inject = {"op": "scale", "keyword": kw, "factor": f} | ({"column": col} if col else {})
        return Fault(4, variant, desc, [inject], [{"op": "replace", "keyword": kw, "body": body}])

    if cls == 8 and variant in HARD_VARIANTS[8]:
        # the contact moves by the thickness of the layer it sits in, staying inside the reservoir
        body = _body(d, "EQUIL")
        depth, k = meta["top"], 0
        while k < meta["nz"] - 1 and depth + meta["dz"][k] < meta["owc"]:
            depth += meta["dz"][k]
            k += 1
        shift = -meta["dz"][k] if variant == "owc_layer_up" else meta["dz"][k]
        new = meta["owc"] + shift
        if not meta["top"] < new < meta["top"] + meta["H"]:
            raise ValueError(f"{variant}: the moved contact would leave the reservoir")
        toks = body.replace("/", "").split()
        toks[2] = f"{new:.1f}"
        where = "up" if shift < 0 else "down"
        unit = "m" if meta["units"] == "METRIC" else "ft"
        return Fault(8, variant, f"oil-water contact one layer ({abs(shift):g} {unit}) {where} from the logged contact",
                     [{"op": "replace", "keyword": "EQUIL", "body": "  " + " ".join(toks) + " /"}],
                     [{"op": "replace", "keyword": "EQUIL", "body": body}])

    if cls == 9:
        body = _body(d, "SWOF")
        return Fault(9, variant, "water relative permeability halved: its endpoint contradicts the core analysis",
                     [{"op": "scale", "keyword": "SWOF", "factor": 0.5, "column": 2}],
                     [{"op": "replace", "keyword": "SWOF", "body": body}])

    if cls == 4:
        old, new = ("METRIC", "FIELD") if meta["units"] == "METRIC" else ("FIELD", "METRIC")
        return Fault(4, variant, f"unit system declared {new} but values are in {old} units",
                     [{"op": "rename", "keyword": old, "new": new}],
                     [{"op": "rename", "keyword": new, "new": old}])

    if cls == 5:
        f = 0.001 if variant == "perm_div1000" else 1000.0
        what = "darcies typed where millidarcies are meant" if f < 1 else "millidarcies scaled up 1000x (unit slip)"
        return Fault(5, variant, f"permeability off by a factor of {fmt(f)}: {what}",
                     [{"op": "scale", "keyword": k, "factor": f} for k in perm_kws],
                     [{"op": "scale", "keyword": k, "factor": 1 / f} for k in perm_kws])

    if cls == 6:
        body = _body(d, "DENSITY")
        toks = body.replace("/", "").split()
        toks[0], toks[1] = toks[1], toks[0]
        return Fault(6, variant, "oil and water surface densities swapped, so oil is heavier than water",
                     [{"op": "replace", "keyword": "DENSITY", "body": "  " + " ".join(toks) + " /"}],
                     [{"op": "replace", "keyword": "DENSITY", "body": body}])

    if cls == 7:
        if variant == "oil_visc_pas":
            body = _body(d, "PVDO")
            return Fault(7, variant, "oil viscosity entered in Pa.s where cP is expected (1000x too low)",
                         [{"op": "scale", "keyword": "PVDO", "factor": 0.001, "column": 3}],
                         [{"op": "replace", "keyword": "PVDO", "body": body}])
        body = _body(d, "PVTW")
        return Fault(7, variant, "water viscosity entered in Pa.s where cP is expected (1000x too low)",
                     [{"op": "scale", "keyword": "PVTW", "factor": 0.001, "column": 4}],
                     [{"op": "replace", "keyword": "PVTW", "body": body}])

    if cls == 8:
        body = _body(d, "EQUIL")
        if variant == "owc_wrong_unit":
            f = 3.28084 if meta["units"] == "METRIC" else 0.3048
            desc = "oil-water contact entered in " + ("feet in a METRIC deck" if f > 1 else "metres in a FIELD deck")
            return Fault(8, variant, desc, [{"op": "scale", "keyword": "EQUIL", "factor": f, "column": 3}],
                         [{"op": "replace", "keyword": "EQUIL", "body": body}])
        return Fault(8, variant, "oil-water contact entered as an elevation (negative) instead of a depth",
                     [{"op": "scale", "keyword": "EQUIL", "factor": -1, "column": 3}],
                     [{"op": "replace", "keyword": "EQUIL", "body": body}])

    if cls == 10:
        f = 100.0 if variant == "poro_percent" else 0.1
        desc = "porosity entered in percent, 100x the fraction" if f > 1 else "porosity 10x too low, a decimal slip"
        return Fault(10, variant, desc, [{"op": "scale", "keyword": "PORO", "factor": f}],
                     [{"op": "scale", "keyword": "PORO", "factor": 1 / f}])

    if cls == 11:
        body = _body(d, "WCONPROD")
        first, rest = body.split("\n", 1)
        bhp = first.replace("/", " / ").split()[-2]
        new = fmt(round(meta["p_init"] * 1.2, 1)) if variant == "prod_bhp_above_initial" else fmt(float(bhp) * 10)
        head, tail = first.rsplit(bhp, 1)
        bad = head + new + tail + "\n" + rest
        assert bad != body, "producer BHP fault not applied"
        return Fault(11, variant, "producer's minimum bottom-hole pressure set above the initial reservoir pressure, "
                     "so it cannot flow", [{"op": "replace", "keyword": "WCONPROD", "body": bad}],
                     [{"op": "replace", "keyword": "WCONPROD", "body": body}])

    if cls == 12:
        f = 10.0 if variant == "dz_x10" else 0.1
        return Fault(12, variant, f"layer thicknesses in DZ {'10x too large' if f > 1 else '10x too small'}, a decimal slip",
                     [{"op": "scale", "keyword": "DZ", "factor": f}],
                     [{"op": "scale", "keyword": "DZ", "factor": 1 / f}])

    if cls == 13:
        if variant == "water_missing":
            return Fault(13, variant, "RUNSPEC does not declare the WATER phase of this oil-water model",
                         [{"op": "delete", "keyword": "WATER"}],
                         [{"op": "insert", "after": "OIL", "keyword": "WATER", "body": ""}])
        return Fault(13, variant, "RUNSPEC declares GAS where this oil-water model needs WATER",
                     [{"op": "rename", "keyword": "WATER", "new": "GAS"}],
                     [{"op": "rename", "keyword": "GAS", "new": "WATER"}])

    raise ValueError(f"no injector for class {cls} variant {variant}")


def all_faults(text: str, meta: dict) -> list[Fault]:
    out = []
    for c in CLASSES:
        for v in variants(c, meta):
            out.append(make(c, v, text, meta))
    return out


def pick(cls: int, text: str, meta: dict, rng: random.Random) -> Fault:
    return make(cls, rng.choice(variants(cls, meta)), text, meta)
