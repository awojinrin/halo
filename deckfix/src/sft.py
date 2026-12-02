"""SFT files from the dataset splits, in Halo's conversation format, with and without the rationale.

  python sft.py build [SPLIT ...]   default train val; writes DECKFIX_DATA/sft/{rationale,plain}/<split>.jsonl
  python sft.py stats [SPLIT ...]   rationale length in Lightning tokens (needs `tokenizers` and DECKFIX_TOKENIZER)

Each row is {"id", "prompt": [system, user, assistant]}: the system and user turns are exactly what eval sends, and
the assistant turn is the ground-truth answer, with the rationale as its first key in the default `rationale` variant.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from statistics import median

import dataset as D
import llm
import rationale as R

OUT = D.DATA / "sft"
VARIANTS = {"rationale": True, "plain": False}
MANIFEST = D.SPLITS_DIR / "sft.json"
TOKENIZER = Path(os.environ.get("DECKFIX_TOKENIZER", Path.home() / ".cache" / "deckfix-tok" / "tokenizer.json"))


def cases(split: str) -> list[dict]:
    return [json.loads(p.read_bytes()) for p in sorted((D.DATA / split).glob("*.json"))]


def row(case: dict, with_rationale: bool) -> dict:
    return dict(id=case["id"], prompt=[dict(role="system", content=llm.SYSTEM), dict(role="user", content=case["prompt"]),
                                       dict(role="assistant", content=R.target(case, with_rationale))])


def cmd_build(splits: list[str]) -> None:
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for split in splits:
        cs = cases(split)
        for name, with_rationale in VARIANTS.items():
            path = OUT / name / f"{split}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            data = "".join(json.dumps(row(c, with_rationale)) + "\n" for c in cs).encode()
            path.write_bytes(data)
            manifest[f"{name}/{split}"] = dict(rows=len(cs), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            print(f"{path}: {len(cs)} rows, {len(data) / 1e6:.1f} MB")
    MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


def cmd_stats(splits: list[str]) -> None:
    from tokenizers import Tokenizer  # noqa: PLC0415 - optional: only length stats need it
    tok = Tokenizer.from_file(str(TOKENIZER))
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for split in splits:
        n = sorted(len(tok.encode(R.build(c)[0], add_special_tokens=False).ids) for c in cases(split))
        stats = dict(median=median(n), p90=n[int(0.9 * (len(n) - 1))], max=n[-1], min=n[0])
        manifest.setdefault(f"rationale/{split}", {})["rationale_tokens"] = stats
        print(f"{split}: rationale tokens {stats}")
    MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if cmd == "build":
        cmd_build(args or ["train", "val"])
    elif cmd == "stats":
        cmd_stats(args or ["train", "val"])
    else:
        print(__doc__)
