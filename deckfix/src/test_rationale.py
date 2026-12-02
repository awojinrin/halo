"""Checks every rationale against its case; no GPU, no API, no OPM runs.

  python test_rationale.py [SPLIT ...]   default: all four splits

For each case: every number the rationale cites is printed in the prompt, is in the fix it proposes, is a stated
constant, or is a ratio, difference, percentage or sum of prompt numbers (or of numbers derived before it) recomputed
here; no hidden fact (how the fault was made) is named; the
answer with the rationale parses to the same verdict, class and edits as without it; and the frozen splits' stored
prompts equal what `llm.build_prompt` makes today, so the eval prompt is unchanged.
"""
from __future__ import annotations

import json
import re
import sys

import dataset as D
import llm
import rationale as R

# words about how the case was made; "injection" and "injector" are wells and stay allowed
HIDDEN = re.compile(r"\binjected\b|\binjecting\b|\bseed|generat|ground.truth|\bvariant|synthetic|template", re.I)


def _match(x: float, pool: set[float]) -> bool:
    return any(abs(x - p) <= 1e-9 * max(1.0, abs(p)) for p in pool)


def check(case: dict) -> list[str]:
    text, derived = R.build(case)
    problems = []
    prompt = set(R.numbers_in(case["prompt"]))
    fix = set(R.numbers_in(json.dumps(case["truth"]["fix"])))
    shown = set()
    for d in derived:  # in order: an input may be a number an earlier derivation printed (a ratio of a sum)
        if not all(_match(x, prompt) or _match(x, shown) for x in d.args):
            problems.append(f"derived {d.kind} inputs {d.args} are not all prompt or earlier derived numbers")
        if abs(float(d.text.replace(",", "")) - R.compute(d.kind, *d.args)) > 0.006 * abs(R.compute(d.kind, *d.args)):
            problems.append(f"derived {d.kind}{d.args} printed as {d.text}")
        shown.add(float(d.text.replace(",", "")))
    for x in R.numbers_in(text):
        if not (_match(x, prompt) or _match(x, fix) or _match(x, shown) or x in R.CONSTANTS):
            problems.append(f"cites {x}, which the prompt does not show")
    problems += [f"names a hidden fact ({m})" for m in HIDDEN.findall(text)]
    plain, rich = json.loads(R.target(case, False)), json.loads(R.target(case, True))
    if next(iter(rich)) != "rationale":
        problems.append("rationale is not the first key")
    a, b = llm.parse_answer(R.target(case, False)), llm.parse_answer(R.target(case, True))
    if a != b or plain != {k: v for k, v in rich.items() if k != "rationale"}:
        problems.append("the rationale changes the parsed answer")
    return problems


if __name__ == "__main__":
    splits = sys.argv[1:] or ["train", "val", "test", "hard"]
    bad = 0
    for split in splits:
        root =D.HERE.parent / "data" if (D.HERE.parent / "data" / split).is_dir() else D.DATA
        cases = [json.loads(p.read_bytes()) for p in sorted((root / split).glob("*.json"))]
        n_bad = 0
        for c in cases:
            problems = check(c)
            if split in ("test", "hard") and c["prompt"] != llm.build_prompt(c):
                problems.append("stored prompt differs from llm.build_prompt")
            if problems:
                n_bad += 1
                if n_bad <= 5:
                    print(f"  {c['id']}: {problems}")
        print(f"{split}: {len(cases) - n_bad}/{len(cases)} rationales pass")
        bad += n_bad
    sys.exit(1 if bad else 0)
