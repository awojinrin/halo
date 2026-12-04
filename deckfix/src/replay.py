"""Replay rows for the re-SFT: base Lightning's own answers to public general prompts, trained beside the deck rows
so the update keeps base behaviour on them. Self-distillation only, never a frontier model's outputs.

  python replay.py fetch               draw the prompts from pinned public sets into deckfix/replay/prompts.jsonl
  python replay.py generate [--limit N] ask base Lightning (OpenRouter, BF16) each prompt: a smoke batch, an estimate
                                       and a stop at DECKFIX_API_MAX_USD; answers are cached
  python replay.py build               keep the answers that pass the filters; write the replay rows and the train
                                       file with them, and record both in splits/sft.json
  python replay.py mix                 rebuild the training file from the deck rows and the published replay rows,
                                       checked against splits/sft.json
Half the prompts ask with thinking on, half off. An answer is kept if it finished, its reasoning fits the 16,384-token
budget we serve with, its row fits max_length, a math answer matches the key and tool calls fit the schema and the reference.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import dataset as D
import general as G
import llm
import pilot

REPLAY = pilot.ROOT / "replay"
RAW = pilot.RES / "replay" / "raw"
SEED = 0
ROUTE = "nemotron-3.5-lightning"
MIXED = "rationale/train+replay"
MAX_LENGTH = 16384  # the re-SFT's max_length: a longer row would be dropped by the trainer
NGRAM = 13
# source: (repo, licence, files, prompts asked, rows kept)
SOURCES = {
    "tulu_if": ("allenai/tulu-3-sft-personas-instruction-following", "odc-by", ["data/train-00000-of-00001.parquet"],
                390, 300),
    "ultrachat": ("HuggingFaceH4/ultrachat_200k", "mit",
                  ["data/train_sft-00000-of-00003-a3ecf92756993583.parquet"], 340, 260),
    "gsm8k": ("openai/gsm8k", "mit", ["main/train-00000-of-00001.parquet"], 180, 150),
    "math": ("EleutherAI/hendrycks_math", "mit",
             [f"{s}/train-00000-of-00001.parquet" for s in ("algebra", "counting_and_probability", "geometry",
                                                           "intermediate_algebra", "number_theory", "prealgebra",
                                                           "precalculus")], 150, 100),
    "hermes_fc": ("NousResearch/hermes-function-calling-v1", "apache-2.0", ["func-calling-singleturn.json"], 320, 250),
}
TOOL_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
TOOL_CALL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def _boxed(text: str) -> str | None:
    """The contents of the last \\boxed{...}, braces balanced."""
    start = text.rfind("\\boxed{")
    if start < 0:
        return None
    depth, i = 0, start + len("\\boxed{") - 1
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i + 1:j]
    return None


BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")


def _final(text: str) -> str | None:
    """The answer's final value: the last \\boxed{...}, else the last **bold** span; the prompts ask for neither."""
    boxed = _boxed(text)
    if boxed is not None:
        return boxed
    bold = BOLD_RE.findall(text)
    return bold[-1] if bold else None


LABEL_RE = re.compile(r"^(final\s+)?answer\s*:?\s*", re.I)


def _math_norm(s: str) -> str:
    s = LABEL_RE.sub("", s.strip()).replace("dfrac", "frac").replace("tfrac", "frac")
    s = re.sub(r"\\(left|right|!|,|;|\s|\$|\(|\)|\[|\])|\\text\{[^}]*\}|\s|\$", "", s)
    return s.rstrip(".").removeprefix("x=")


def _math_equal(got: str, gold: str) -> bool:
    a, b = _math_norm(got), _math_norm(gold)
    if a == b:
        return True
    try:
        return abs(float(a) - float(b)) < 1e-9
    except ValueError:
        return False


def _math_ok(text: str, gold: str) -> bool:
    """The boxed answer, the last bold span or the last line, labels like "Answer:" removed, equals the key."""
    lines = [line for line in text.strip().splitlines() if line.strip()]
    candidates = [_boxed(text), *BOLD_RE.findall(text)[-1:], *lines[-1:]]
    return any(c is not None and _math_equal(c, gold) for c in candidates)


def _ngrams(text: str) -> set[tuple[str, ...]]:
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i + NGRAM]) for i in range(len(w) - NGRAM + 1)}


def _eval_ngrams() -> set[tuple[str, ...]]:
    return {g for i in G.load(list(G.SIZES)) for m in i["messages"] for g in _ngrams(m["content"])}


def _items(name: str, rows: list[dict]) -> list[dict]:
    """Every usable prompt of a source as {id, source, messages, tools?, gold?}, in the source's order."""
    if name == "tulu_if":
        return [dict(id=f"tulu_if_{r['id']}", messages=[dict(role="user", content=r["prompt"])]) for r in rows]
    if name == "ultrachat":
        return [dict(id=f"ultrachat_{r['prompt_id'][:16]}", messages=[dict(role="user", content=r["prompt"])])
                for r in rows if len(r["prompt"]) < 6000]
    if name == "gsm8k":
        return [dict(id=f"gsm8k_train_{i}", messages=[dict(role="user", content=r["question"])],
                     gold=r["answer"].split("####")[-1].strip()) for i, r in enumerate(rows)]
    if name == "math":
        return [dict(id=f"math_{r['type'].lower().replace(' ', '_').replace('&', 'and')}_{i}",
                     messages=[dict(role="user", content=r["problem"])], gold=_boxed(r["solution"]))
                for i, r in enumerate(rows) if _boxed(r["solution"])]
    out = []
    for r in rows:
        turns = {t["from"]: t["value"] for t in r["conversations"]}
        tools = json.loads(r["tools"]) if isinstance(r["tools"], str) else r["tools"]
        gold = [json.loads(c) for c in TOOL_CALL_RE.findall(turns.get("gpt", ""))]
        if gold and turns.get("human") and all(TOOL_NAME_RE.match(t["function"]["name"]) for t in tools):
            out.append(dict(id=f"hermes_fc_{r['id']}", messages=[dict(role="user", content=turns["human"])],
                            tools=tools, gold=gold))
    return out


def cmd_fetch() -> None:
    REPLAY.mkdir(exist_ok=True)
    banned = _eval_ngrams()
    prompts, sources = [], {}
    for name, (repo, licence, files, asked, kept) in SOURCES.items():
        rev = G._revision(repo)
        rows = []
        for f in files:
            data = G._get(repo, rev, f)
            rows += json.loads(data) if f.endswith(".json") else G._parquet_rows(data)
        items = _items(name, rows)
        random.Random(SEED).shuffle(items)
        clean = [i for i in items if not any(g in banned for m in i["messages"] for g in _ngrams(m["content"]))]
        take = clean[:asked]
        for n, i in enumerate(take):
            prompts.append(dict(i, source=name, thinking=n % 2 == 0))
        sources[name] = dict(repo=repo, revision=rev, licence=licence, files=files, usable=len(items),
                             dropped_for_overlap=len(items) - len(clean), asked=len(take), kept_target=kept)
        print(f"{name}: {len(take)} prompts from {repo}@{rev[:12]} ({len(items) - len(clean)} dropped for overlap)")
    (REPLAY / "prompts.jsonl").write_text("".join(json.dumps(p) + "\n" for p in prompts))
    (REPLAY / "sources.json").write_text(json.dumps(sources, indent=1) + "\n")


def load_prompts() -> list[dict]:
    return [json.loads(line) for line in (REPLAY / "prompts.jsonl").read_text().splitlines()]


def route(p: dict) -> str:
    return f"{ROUTE}{'' if p['thinking'] else llm.NOTHINK}@{SEED}"


def ask(p: dict) -> tuple[dict, bool]:
    """The cached answer, else one request cached on success; and whether it was asked now."""
    cache = RAW / f"{p['id']}.json"
    if cache.exists():
        return json.loads(cache.read_text()), False
    r = route(p)
    resp = llm.call(r, p["messages"], seed=llm.request_seed(r, p["id"]), tools=p.get("tools"))
    if not resp["error"]:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(resp))
    return resp, True


def cmd_generate(limit: int | None, concurrency: int, smoke: int) -> None:
    """A smoke batch of `smoke` prompts per mode, then an estimate from its mean cost per mode, which stops the run if
    it is over the cap; then the rest `concurrency` at a time, stopping once spend reaches the cap."""
    cap = pilot.API_MAX_USD
    prompts = load_prompts()[:limit]
    todo = [p for p in prompts if not (RAW / f"{p['id']}.json").exists()]
    print(f"{len(prompts)} prompts, {len(todo)} to ask, cap ${cap:.2f}", flush=True)
    spent, costs, errors, lock = 0.0, {True: [], False: []}, [0], threading.Lock()
    stop = threading.Event()

    def one(p: dict) -> None:
        nonlocal spent
        if stop.is_set():
            return
        resp, fresh = ask(p)
        with lock:
            if resp["error"]:
                errors[0] += 1
                print(f"  {p['id']}: {resp['error'][:200]}", flush=True)
                if errors[0] >= pilot.STOP_AFTER_ERRORS:
                    stop.set()
                return
            errors[0] = 0
            cost = (llm.cost_usd(route(p), resp["usage"]) or 0.0) if fresh else 0.0
            spent += cost
            costs[p["thinking"]].append(cost)
            if spent >= cap:
                stop.set()

    def run(batch: list[dict]) -> None:
        with ThreadPoolExecutor(concurrency) as ex:
            for f in as_completed([ex.submit(one, p) for p in batch]):
                f.result()

    first = [p for mode in (True, False) for p in [q for q in todo if q["thinking"] == mode][:smoke]]
    t0 = time.time()
    run(first)
    rest = [p for p in todo if p not in first]
    mean = {m: sum(c) / len(c) for m, c in costs.items() if c}
    estimate = spent + sum(mean.get(p["thinking"], max(mean.values(), default=0.0)) for p in rest)
    print(f"smoke: {len(first)} answers in {time.time() - t0:.0f} s, ${spent:.4f}; mean per answer "
          + ", ".join(f"thinking {'on' if m else 'off'} ${c:.5f}" for m, c in mean.items())
          + f"; estimate ${estimate:.2f} for all {len(todo)} (cap ${cap:.2f})", flush=True)
    if stop.is_set() or estimate > cap:
        raise SystemExit("stopped after the smoke: " + ("errors or spend" if stop.is_set() else "estimate over cap"))
    run(rest)
    asked = sum(len(c) for c in costs.values())
    print(f"{asked} answers asked now, ${spent:.4f} spent in {time.time() - t0:.0f} s"
          + ("; STOPPED early" if stop.is_set() else ""), flush=True)
    if stop.is_set():
        raise SystemExit(1)


def _calls_fit(got: list[dict], tools: list[dict], want: list[dict]) -> bool:
    """Each call names a declared tool with only declared arguments and every required one; the first is the
    reference's first function and every function called is among the reference's. Values are not compared: the
    references often invent paths, or call tools that need an earlier call's result."""
    schema = {t["function"]["name"]: t["function"].get("parameters") or {} for t in tools}
    names = [c["name"] for c in want]
    for c in got:
        params = schema.get(c["name"])
        if params is None or not isinstance(c["arguments"], dict) or c["name"] not in names:
            return False
        props = params.get("properties") or {}
        if any(k not in props for k in c["arguments"]) or any(r not in c["arguments"] for r in params.get("required", [])):
            return False
    return bool(got) and got[0]["name"] == names[0]


def verdict(p: dict, resp: dict) -> str:
    """'keep', or why the answer is dropped."""
    u = resp.get("usage") or {}
    calls = u.get("tool_calls") or []
    reasoning = resp.get("reasoning", "")
    if resp.get("error"):
        return "error"
    if u.get("finish_reason") not in ("stop", "tool_calls"):
        return f"finish {u.get('finish_reason')}"
    if p["thinking"] != bool(reasoning.strip()):
        return "thinking mode not followed"
    if u.get("thoughtsTokenCount", 0) > llm.REASONING_BUDGET:
        return "reasoning over budget"
    if u.get("promptTokenCount", 0) + u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0) + 16 > MAX_LENGTH:
        return "row over max_length"
    if p["source"] == "hermes_fc":
        return "keep" if _calls_fit(calls, p["tools"], p["gold"]) else "tool calls do not fit"
    if calls or not resp["text"].strip():
        return "no text answer"
    if p["source"] == "gsm8k":
        final = _final(resp["text"])
        text = final if final is not None and G.NUMBER_RE.search(final) else resp["text"]
        return "keep" if G.grade_gsm8k(dict(gold=p["gold"]), text, []) else "wrong answer"
    if p["source"] == "math":
        return "keep" if _math_ok(resp["text"], p["gold"]) else "wrong answer"
    return "keep"


def row(p: dict, resp: dict) -> dict:
    """A Halo SFT row: the user turn and base Lightning's reply, with its reasoning and tool calls; tool arguments
    and tools are JSON text so every row loads under one Arrow schema."""
    reply = dict(role="assistant", content=resp["text"].strip())
    if p["thinking"]:
        reply["reasoning_content"] = resp["reasoning"]
    calls = (resp.get("usage") or {}).get("tool_calls") or []
    if calls:
        reply["tool_calls"] = [dict(type="function", function=dict(name=c["name"], arguments=json.dumps(c["arguments"])))
                               for c in calls]
    out = dict(id=f"replay_{p['id']}", prompt=[*p["messages"], reply])
    if p.get("tools"):
        out["tools"] = json.dumps(p["tools"])
    return out


def _mixed(replay_lines: list[str]) -> list[str]:
    """The deck train rows and the replay rows, shuffled with SEED."""
    mixed = (D.DATA / "sft" / "rationale" / "train.jsonl").read_text().splitlines() + replay_lines
    random.Random(SEED).shuffle(mixed)
    return mixed


def cmd_build() -> None:
    prompts = load_prompts()
    kept, why = {}, {}
    for p in prompts:
        cache = RAW / f"{p['id']}.json"
        v = verdict(p, json.loads(cache.read_text())) if cache.exists() else "not asked"
        why.setdefault(p["source"], {}).setdefault(v, 0)
        why[p["source"]][v] += 1
        target = SOURCES[p["source"]][4]
        if v == "keep" and len(kept.setdefault(p["source"], [])) < target:
            kept[p["source"]].append(row(p, json.loads(cache.read_text())))
    for s, vs in why.items():
        on = sum("reasoning_content" in r["prompt"][-1] for r in kept.get(s, []))
        print(f"{s}: kept {len(kept.get(s, []))}/{SOURCES[s][4]} ({on} thinking on); {vs}")
    rows = [json.dumps(r) for s in SOURCES for r in kept.get(s, [])]
    manifest = json.loads((D.SPLITS_DIR / "sft.json").read_text())
    for name, lines in (("replay", rows), (MIXED, _mixed(rows))):
        data = "".join(line + "\n" for line in lines).encode()
        path = D.DATA / "sft" / f"{name}.jsonl"
        path.write_bytes(data)
        manifest[name] = dict(rows=len(lines), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        print(f"{path}: {len(lines)} rows, {len(data) / 1e6:.1f} MB")
    manifest["replay"]["generator"] = f"openrouter: {llm.ENDPOINTS[ROUTE].model} (BF16 providers), seed {SEED}"
    manifest["replay"]["verdicts"] = why
    (D.SPLITS_DIR / "sft.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


def cmd_mix() -> None:
    """Rebuild the training file from the deck rows and the published replay rows, and exit non-zero unless it
    matches the manifest: the rebuild path, which cannot regenerate the replay answers themselves."""
    want = json.loads((D.SPLITS_DIR / "sft.json").read_text())[MIXED]["sha256"]
    data = "".join(line + "\n" for line in _mixed((D.DATA / "sft" / "replay.jsonl").read_text().splitlines())).encode()
    (D.DATA / "sft" / f"{MIXED}.jsonl").write_bytes(data)
    got = hashlib.sha256(data).hexdigest()
    print(f"{MIXED}: {'matches' if got == want else 'DIFFERS from'} the manifest")
    if got != want:
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "generate", "build", "mix"])
    ap.add_argument("--limit", type=int)
    ap.add_argument("--concurrency", type=int, default=16)
    ap.add_argument("--smoke", type=int, default=4, help="prompts per thinking mode in the smoke batch")
    a = ap.parse_args()
    {"fetch": cmd_fetch, "build": cmd_build, "mix": cmd_mix}.get(a.cmd, lambda: cmd_generate(a.limit, a.concurrency, a.smoke))()
