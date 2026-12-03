"""SFT files from the dataset splits, in Halo's conversation format, with and without the rationale.

  python sft.py build [SPLIT ...]   default train val; writes DECKFIX_DATA/sft/{rationale,plain}/<split>.jsonl
  python sft.py rebuild [SPLIT ...] the same, checked against the committed manifest, which it leaves unchanged
  python sft.py stats [SPLIT ...]   rationale length in Lightning tokens (needs `tokenizers` and DECKFIX_TOKENIZER)
  python sft.py subset N [SEED]     N train rows drawn with SEED (default 0), for a smoke run; prints the file
  python sft.py lengths FILE        whole rows rendered with Lightning's chat template: tokens per row (also jinja2)

Each row is {"id", "prompt": [system, user, assistant]}: the system and user turns are exactly what eval sends, and
the assistant turn is the ground-truth answer, with the rationale as its first key in the default `rationale` variant.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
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
CHAT_TEMPLATE = TOKENIZER.with_name("chat_template.jinja")  # the hub release's, beside its tokenizer.json


def cases(split: str) -> list[dict]:
    return [json.loads(p.read_bytes()) for p in sorted((D.DATA / split).glob("*.json"))]


def row(case: dict, with_rationale: bool) -> dict:
    return dict(id=case["id"], prompt=[dict(role="system", content=llm.SYSTEM), dict(role="user", content=case["prompt"]),
                                       dict(role="assistant", content=R.target(case, with_rationale))])


def cmd_build(splits: list[str], rebuild: bool = False) -> None:
    """Write both variants of each split and record their sha256. rebuild=True compares each file with the committed
    manifest instead of writing it, and exits non-zero on any difference."""
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    want, built = dict(manifest), []
    for split in splits:
        cs = cases(split)
        for name, with_rationale in VARIANTS.items():
            path = OUT / name / f"{split}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            data = "".join(json.dumps(row(c, with_rationale)) + "\n" for c in cs).encode()
            path.write_bytes(data)
            built.append(f"{name}/{split}")
            manifest[f"{name}/{split}"] = dict(rows=len(cs), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            print(f"{path}: {len(cs)} rows, {len(data) / 1e6:.1f} MB")
    if rebuild:
        diff = [k for k in built if want.get(k, {}).get("sha256") != manifest[k]["sha256"]]
        print(f"rebuilt {len(built) - len(diff)}/{len(built)} files match the manifest"
              f"{'; DIFFER: ' + ', '.join(diff) if diff else ''}")
        if diff:
            raise SystemExit(1)
        return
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


def cmd_subset(n: int, seed: int) -> Path:
    rows = (OUT / "rationale" / "train.jsonl").read_text().splitlines()
    keep = sorted(random.Random(seed).sample(range(len(rows)), n))
    path = OUT / "rationale" / f"train-{n}-seed{seed}.jsonl"
    path.write_text("".join(rows[i] + "\n" for i in keep))
    print(path)
    return path


def _render(messages: list[dict], **kw) -> str:
    """The hub chat template, rendered as transformers does (trim and lstrip blocks, loop controls)."""
    import jinja2  # noqa: PLC0415 - optional: only length stats need it
    env = jinja2.Environment(trim_blocks=True, lstrip_blocks=True, extensions=["jinja2.ext.loopcontrols"])
    env.filters["tojson"] = lambda x, **_: json.dumps(x)
    return env.from_string(CHAT_TEMPLATE.read_text()).render(messages=messages, bos_token="", eos_token="", **kw)


def cmd_lengths(path: Path) -> None:
    """Tokens per whole row as training renders it, the trained (assistant) share, and a check that the trained turn
    opens exactly where thinking-off inference's generation prompt ends."""
    from tokenizers import Tokenizer  # noqa: PLC0415 - optional: only length stats need it
    tok = Tokenizer.from_file(str(TOKENIZER))
    whole, trained = [], []
    for line in path.read_text().splitlines():
        msgs = json.loads(line)["prompt"]
        full = _render(msgs)
        prompt = _render(msgs[:-1], add_generation_prompt=True, enable_thinking=False)
        if not full.startswith(prompt):
            raise SystemExit("the rendered row does not extend the thinking-off generation prompt:\n"
                             f"{prompt[-200:]!r}\nvs\n{full[len(prompt) - 200:len(prompt) + 40]!r}")
        whole.append(len(tok.encode(full, add_special_tokens=False).ids))
        trained.append(whole[-1] - len(tok.encode(prompt, add_special_tokens=False).ids))
    for name, n in (("whole row", sorted(whole)), ("after the generation prompt", sorted(trained))):
        print(f"{name}: rows {len(n)}, median {median(n)}, p95 {n[int(0.95 * (len(n) - 1))]}, max {n[-1]}, "
              f"total {sum(n):,}")
    print("every row extends the thinking-off generation prompt; that prompt ends: "
          f"{_render(msgs[:-1], add_generation_prompt=True, enable_thinking=False)[-40:]!r}")


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if cmd == "build":
        cmd_build(args or ["train", "val"])
    elif cmd == "rebuild":
        cmd_build(args or ["train", "val"], rebuild=True)
    elif cmd == "stats":
        cmd_stats(args or ["train", "val"])
    elif cmd == "subset":
        cmd_subset(int(args[0]), int(args[1]) if len(args) > 1 else 0)
    elif cmd == "lengths":
        cmd_lengths(Path(args[0]))
    else:
        print(__doc__)
