"""Minimal ECLIPSE/OPM deck handling.

A deck is split into keyword blocks: a keyword line followed by its data lines,
up to the next keyword line. Edits (used both to inject faults and to apply a
model's fix) work on those blocks.

Edit ops (dicts):
  {"op": "replace", "keyword": K, "occurrence": 1, "body": "<data lines>"}
  {"op": "scale",   "keyword": K, "factor": f, "column": c (optional, 1-based), "occurrence": 1}
  {"op": "rename",  "keyword": K, "new": K2, "occurrence": 1}
  {"op": "delete",  "keyword": K, "occurrence": 1}
  {"op": "insert",  "after": K, "after_occurrence": 1, "keyword": K2, "body": "<data lines or empty>"}
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

KW_RE = re.compile(r"^([A-Z][A-Z0-9_+-]{0,7})\s*(?:--.*)?$")
SECTIONS = ["RUNSPEC", "GRID", "EDIT", "PROPS", "REGIONS", "SOLUTION", "SUMMARY", "SCHEDULE"]
NUM_RE = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eEdD][-+]?\d+)?$")
REPEAT_RE = re.compile(r"^(\d+)\*(.*)$")


@dataclass
class Block:
    name: str
    header: str
    body: list[str] = field(default_factory=list)
    section: str = ""


@dataclass
class Deck:
    preamble: list[str]
    blocks: list[Block]

    @classmethod
    def parse(cls, text: str) -> "Deck":
        preamble: list[str] = []
        blocks: list[Block] = []
        section = ""
        for line in text.splitlines():
            m = KW_RE.match(line.rstrip())
            if m:
                name = m.group(1)
                if name in SECTIONS:
                    section = name
                blocks.append(Block(name=name, header=line.rstrip(), section=section))
            elif blocks:
                blocks[-1].body.append(line.rstrip())
            else:
                preamble.append(line.rstrip())
        return cls(preamble, blocks)

    def text(self) -> str:
        out = list(self.preamble)
        for b in self.blocks:
            out.append(b.header)
            out.extend(b.body)
        return "\n".join(out) + "\n"

    def find(self, name: str, occurrence: int = 1) -> int:
        n = 0
        for i, b in enumerate(self.blocks):
            if b.name == name.upper():
                n += 1
                if n == occurrence:
                    return i
        raise KeyError(f"keyword {name} (occurrence {occurrence}) not found")

    def get(self, name: str, occurrence: int = 1) -> Block:
        return self.blocks[self.find(name, occurrence)]

    def has(self, name: str) -> bool:
        return any(b.name == name.upper() for b in self.blocks)

    def section_of(self, name: str) -> str:
        return self.get(name).section


# ---------------------------------------------------------------- numbers

def data_tokens(body: list[str]) -> list[str]:
    toks: list[str] = []
    for line in body:
        line = line.split("--", 1)[0]
        toks.extend(line.replace("/", " / ").split())
    return toks


def numeric_values(body: list[str]) -> list[float]:
    """Expand N*v repeats; skip defaults (N*), quotes and slashes."""
    vals: list[float] = []
    for t in data_tokens(body):
        m = REPEAT_RE.match(t)
        if m:
            if m.group(2) and NUM_RE.match(m.group(2)):
                vals.extend([float(m.group(2).replace("d", "e").replace("D", "e"))] * int(m.group(1)))
            continue
        if NUM_RE.match(t):
            vals.append(float(t.replace("d", "e").replace("D", "e")))
    return vals


def records(body: list[str]) -> list[list[str]]:
    """Split a keyword body into '/'-terminated records of tokens."""
    recs: list[list[str]] = []
    cur: list[str] = []
    for t in data_tokens(body):
        if t == "/":
            recs.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        recs.append(cur)
    return recs


def fmt(v: float) -> str:
    if v == 0:
        return "0"
    if abs(v) >= 1e5 or abs(v) < 1e-3:
        return f"{v:.6g}"
    return f"{v:.6g}"


def _scale_token(t: str, f: float) -> str:
    m = REPEAT_RE.match(t)
    if m and m.group(2) and NUM_RE.match(m.group(2)):
        return f"{m.group(1)}*{fmt(float(m.group(2)) * f)}"
    if NUM_RE.match(t):
        return fmt(float(t.replace("d", "e").replace("D", "e")) * f)
    return t


def scale_body(body: list[str], factor: float, column: int | None = None) -> list[str]:
    out = []
    for line in body:
        code, sep, comment = line.partition("--")
        if not code.strip():
            out.append(line)
            continue
        lead = code[: len(code) - len(code.lstrip())]
        toks = code.replace("/", " / ").split()
        if column is None:
            toks = [_scale_token(t, factor) for t in toks]
        else:
            # column-wise: count only data tokens on this line (tables: one row per line)
            idx = 0
            for i, t in enumerate(toks):
                if t == "/":
                    continue
                idx += 1
                if idx == column:
                    toks[i] = _scale_token(t, factor)
        new = lead + " ".join(toks).replace(" /", " /")
        out.append(new + (sep + comment if sep else ""))
    return out


# ---------------------------------------------------------------- edits

class EditError(Exception):
    pass


def apply_edits(text: str, edits: list[dict]) -> tuple[str, list[str]]:
    """Apply edits in order. Returns (new_text, log). Bad edits are skipped and logged."""
    deck = Deck.parse(text)
    log: list[str] = []
    for e in edits or []:
        try:
            _apply_one(deck, e)
            log.append(f"ok: {e.get('op')} {e.get('keyword', '')}")
        except (KeyError, ValueError, TypeError, EditError) as ex:
            log.append(f"skipped: {e.get('op')} {e.get('keyword', '')}: {ex}")
    return deck.text(), log


def _text(e: dict, key: str) -> str:
    """A string field of a model's edit; any other JSON type makes the edit malformed."""
    v = e.get(key) or ""
    if not isinstance(v, str):
        raise EditError(f"{key} must be a string, not {type(v).__name__}")
    return v


def _body_lines(body: str) -> list[str]:
    lines = body.splitlines()
    return [l if l.startswith((" ", "\t", "/", "-")) or not l.strip() else "  " + l for l in lines]


def _apply_one(deck: Deck, e: dict) -> None:
    op = _text(e, "op").lower()
    kw = _text(e, "keyword").upper().strip()
    occ = int(e.get("occurrence") or 1)
    if op == "replace":
        b = deck.get(kw, occ)
        new = _body_lines(_text(e, "body"))
        # multi-record keywords (COMPDAT, WCONINJE, ...) close with a lone "/" line; keep it if the edit omits it
        last_old = next((l.strip() for l in reversed(b.body) if l.strip() and not l.strip().startswith("--")), "")
        last_new = next((l.strip() for l in reversed(new) if l.strip() and not l.strip().startswith("--")), "")
        if last_old == "/" and last_new != "/":
            new.append("/")
        b.body = new
    elif op == "scale":
        b = deck.get(kw, occ)
        col = e.get("column")
        b.body = scale_body(b.body, float(e["factor"]), int(col) if col else None)
    elif op == "rename":
        b = deck.get(kw, occ)
        new = str(e["new"]).upper().strip()
        if not KW_RE.match(new):
            raise EditError(f"bad keyword name {new!r}")
        b.name, b.header = new, new
    elif op == "delete":
        del deck.blocks[deck.find(kw, occ)]
    elif op == "insert":
        after = _text(e, "after").upper().strip()
        i = deck.find(after, int(e.get("after_occurrence") or 1))
        if not KW_RE.match(kw):
            raise EditError(f"bad keyword name {kw!r}")
        sec = deck.blocks[i].section
        deck.blocks.insert(i + 1, Block(name=kw, header=kw, body=_body_lines(_text(e, "body")), section=sec))
    else:
        raise EditError(f"unknown op {op!r}")


# ---------------------------------------------------------------- prompt view

def summarized(text: str, max_values: int = 60) -> str:
    """Deck text with large numeric arrays replaced by a one-line summary."""
    deck = Deck.parse(text)
    dims = None
    if deck.has("DIMENS"):
        v = numeric_values(deck.get("DIMENS").body)
        if len(v) >= 3:
            dims = tuple(int(x) for x in v[:3])
    out = list(deck.preamble)
    for b in deck.blocks:
        out.append(b.header)
        vals = numeric_values(b.body)
        is_array = b.section in ("GRID", "EDIT", "REGIONS") and len(vals) > max_values
        if not is_array:
            out.extend(b.body)
            continue
        line = f"  -- [{len(vals)} values summarized: min {fmt(min(vals))}, mean {fmt(sum(vals)/len(vals))}, max {fmt(max(vals))}"
        if dims and len(vals) == dims[0] * dims[1] * dims[2]:
            per = dims[0] * dims[1]
            means = [sum(vals[k*per:(k+1)*per]) / per for k in range(dims[2])]
            line += "; layer means " + ", ".join(fmt(m) for m in means)
        out.append(line + "]")
        out.append("  /")
    return "\n".join(out) + "\n"
