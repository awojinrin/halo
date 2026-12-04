"""General-skills check: instruction following, knowledge, math and tool calling on fixed public subsets.

  python general.py fetch                 download the public sets at pinned revisions; write the fixed subsets
  python general.py check                 grade every suite's reference answers: each grader must score them 100%
  python general.py eval MODEL [...]      ask a model every item, grade the answers (--suites, --concurrency)
  python general.py report MODEL [...]    one table per suite and model

Our own guard against drift from base Lightning, not a copy of the organizers' private general check. MODEL is a
vllm-* route of llm.py, with -nothink and @SEED as in pilot.py. IFEval is graded with lm-eval's instruction checkers
(lm-eval[ifeval]==0.4.13); the other graders are here. The subsets are committed in deckfix/general/.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import llm
import pilot

GENERAL = pilot.ROOT / "general"
RES = pilot.RES / "general"
HF = "https://huggingface.co/datasets"
# Public sets at the revisions the subsets were drawn from; each licence allows redistributing the subset.
SOURCES = {
    "ifeval": dict(repo="google/IFEval", licence="apache-2.0", files=["ifeval_input_data.jsonl"]),
    "mmlu_pro": dict(repo="TIGER-Lab/MMLU-Pro", licence="mit", files=["data/test-00000-of-00001.parquet"]),
    "gsm8k": dict(repo="openai/gsm8k", licence="mit", files=["main/test-00000-of-00001.parquet"]),
    "bfcl": dict(repo="gorilla-llm/Berkeley-Function-Calling-Leaderboard", licence="apache-2.0",
                 files=["BFCL_v3_simple.json", "possible_answer/BFCL_v3_simple.json",
                        "BFCL_v3_multiple.json", "possible_answer/BFCL_v3_multiple.json"]),
}
SIZES = {"ifeval": 300, "mmlu_pro": 280, "gsm8k": 250, "bfcl": 200}  # about 1,000 requests per model and mode
SUBSET_SEED = 0
MMLU_LETTERS = "ABCDEFGHIJ"
MMLU_INSTRUCTION = ("Think step by step, then finish with the line \"The answer is (X)\", where X is the letter of the "
                    "correct option.")
GSM8K_INSTRUCTION = "Solve the problem step by step, then give the final answer on the last line as \"#### <number>\"."


def _get(repo: str, rev: str, path: str) -> bytes:
    with urllib.request.urlopen(f"{HF}/{repo}/resolve/{rev}/{path}", timeout=120) as r:
        return r.read()


def _revision(repo: str) -> str:
    with urllib.request.urlopen(f"https://huggingface.co/api/datasets/{repo}", timeout=60) as r:
        return json.loads(r.read())["sha"]


def _parquet_rows(data: bytes) -> list[dict]:
    import pyarrow.parquet as pq  # noqa: PLC0415 - optional: only `fetch` reads parquet
    return pq.read_table(io.BytesIO(data)).to_pylist()


def _jsonl(data: bytes) -> list[dict]:
    return [json.loads(line) for line in data.decode().splitlines() if line.strip()]


def _ifeval(rows: list[dict], rng: random.Random) -> list[dict]:
    return [dict(id=f"ifeval_{r['key']}", messages=[dict(role="user", content=r["prompt"])],
                 gold=dict(key=r["key"], instruction_id_list=r["instruction_id_list"], kwargs=r["kwargs"],
                           prompt=r["prompt"]))
            for r in rng.sample(rows, SIZES["ifeval"])]


def _mmlu_pro(rows: list[dict], rng: random.Random) -> list[dict]:
    cats = sorted({r["category"] for r in rows})
    per = SIZES["mmlu_pro"] // len(cats)
    out = []
    for cat in cats:
        for r in rng.sample([r for r in rows if r["category"] == cat], per):
            opts = "\n".join(f"({MMLU_LETTERS[i]}) {o}" for i, o in enumerate(r["options"]))
            out.append(dict(id=f"mmlu_pro_{r['question_id']}", category=cat,
                            messages=[dict(role="user", content=f"{r['question']}\n\n{opts}\n\n{MMLU_INSTRUCTION}")],
                            gold=r["answer"]))
    return out


def _gsm8k(rows: list[dict], rng: random.Random) -> list[dict]:
    idx = rng.sample(range(len(rows)), SIZES["gsm8k"])
    return [dict(id=f"gsm8k_{i}", messages=[dict(role="user", content=f"{rows[i]['question']}\n\n{GSM8K_INSTRUCTION}")],
                 gold=rows[i]["answer"].split("####")[-1].strip()) for i in sorted(idx)]


_BFCL_TYPES = {"dict": "object", "float": "number", "tuple": "array", "any": None}


def _schema(p: dict) -> dict:
    """A BFCL parameter schema in JSON Schema: dict, float and tuple become object, number and array."""
    out = {}
    for k, v in p.items():
        if k == "type":
            if _BFCL_TYPES.get(v, v) is not None:
                out["type"] = _BFCL_TYPES.get(v, v)
        elif k in ("properties",):
            out[k] = {name: _schema(s) for name, s in v.items()}
        elif k == "items":
            out[k] = _schema(v)
        else:
            out[k] = v
    return out


def tool_name(name: str) -> str:
    """OpenAI tool names allow no dots, so `math.factorial` is offered as `math_factorial`, as BFCL does."""
    return name.replace(".", "_")


def _bfcl(files: dict[str, list[dict]], rng: random.Random) -> list[dict]:
    out = []
    for cat in ("simple", "multiple"):
        qs = files[f"BFCL_v3_{cat}.json"]
        answers = {a["id"]: a["ground_truth"] for a in files[f"possible_answer/BFCL_v3_{cat}.json"]}
        for q in rng.sample(qs, SIZES["bfcl"] // 2):
            tools = [dict(type="function", function=dict(name=tool_name(f["name"]), description=f["description"],
                                                         parameters=_schema(f["parameters"]))) for f in q["function"]]
            out.append(dict(id=f"bfcl_{q['id']}", category=cat, messages=q["question"][0], tools=tools,
                            functions=q["function"], gold=answers[q["id"]]))
    return out


def cmd_fetch() -> None:
    GENERAL.mkdir(exist_ok=True)
    sources = {}
    for suite, src in SOURCES.items():
        rev = _revision(src["repo"])
        raw = {f: _get(src["repo"], rev, f) for f in src["files"]}
        rng = random.Random(SUBSET_SEED)
        if suite == "bfcl":
            items = _bfcl({f: _jsonl(b) for f, b in raw.items()}, rng)
        else:
            (data,) = raw.values()
            rows = _jsonl(data) if src["files"][0].endswith(".jsonl") else _parquet_rows(data)
            items = {"ifeval": _ifeval, "mmlu_pro": _mmlu_pro, "gsm8k": _gsm8k}[suite](rows, rng)
        (GENERAL / f"{suite}.jsonl").write_text("".join(json.dumps(i) + "\n" for i in items))
        sources[suite] = dict(repo=src["repo"], revision=rev, licence=src["licence"], files=src["files"],
                              items=len(items), subset_seed=SUBSET_SEED)
        print(f"{suite}: {len(items)} items from {src['repo']}@{rev[:12]}")
    (GENERAL / "sources.json").write_text(json.dumps(sources, indent=1) + "\n")


def load(suites: list[str]) -> list[dict]:
    return [dict(json.loads(line), suite=s) for s in suites
            for line in (GENERAL / f"{s}.jsonl").read_text().splitlines()]


# ------------------------------------------------------------------ graders: (item, text, tool_calls) -> bool

def grade_ifeval(item: dict, text: str, calls: list[dict]) -> bool:
    from lm_eval.tasks.ifeval import utils  # noqa: PLC0415 - optional: only IFEval grading needs lm-eval
    return bool(utils.process_results(item["gold"], [text])["prompt_level_strict_acc"])


MMLU_RE = re.compile(r"answer is \(?([A-J])\)?", re.I)


def grade_mmlu_pro(item: dict, text: str, calls: list[dict]) -> bool:
    found = MMLU_RE.findall(text)
    return bool(found) and found[-1].upper() == item["gold"]


NUMBER_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _number(s: str) -> float | None:
    found = NUMBER_RE.findall(s.replace("$", ""))
    return float(found[-1].replace(",", "")) if found else None


def grade_gsm8k(item: dict, text: str, calls: list[dict]) -> bool:
    """The number after the last `####`, else the last number in the answer, equals the reference."""
    tail = text.rsplit("####", 1)[-1] if "####" in text else text
    got, want = _number(tail), _number(item["gold"])
    return got is not None and want is not None and abs(got - want) < 1e-6


def _norm(v):
    """BFCL's string standardization: case, spaces and punctuation do not count."""
    if isinstance(v, str):
        return re.sub(r"[ ,./\-_*^]", "", v).lower()
    if isinstance(v, list):
        return [_norm(x) for x in v]
    if isinstance(v, dict):
        return {k: _norm(x) for k, x in v.items()}
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return float(v)
    return v


def _value_ok(got, accepted: list) -> bool:
    return any(_norm(got) == _norm(a) for a in accepted if a != "")


def grade_bfcl(item: dict, text: str, calls: list[dict]) -> bool:
    """BFCL's AST check for one expected call: exactly one call to the expected function, every argument a declared
    parameter with an accepted value, every required parameter present, and an omitted one optional ("" accepted)."""
    if len(calls) != 1 or not isinstance(calls[0]["arguments"], dict):
        return False
    (want_name, accepted), = item["gold"][0].items()
    if calls[0]["name"] != tool_name(want_name):
        return False
    fn = next(f for f in item["functions"] if f["name"] == want_name)
    args = calls[0]["arguments"]
    if any(k not in accepted for k in args) or any(r not in args for r in fn["parameters"].get("required", [])):
        return False
    return all(_value_ok(args[k], v) if k in args else "" in v for k, v in accepted.items())


GRADERS = {"ifeval": grade_ifeval, "mmlu_pro": grade_mmlu_pro, "gsm8k": grade_gsm8k, "bfcl": grade_bfcl}


def _reference(item: dict) -> tuple[str, list[dict]]:
    """A reference answer built from the gold: what a correct model would return."""
    if item["suite"] == "mmlu_pro":
        return f"Reasoning.\nThe answer is ({item['gold']})", []
    if item["suite"] == "gsm8k":
        return f"Reasoning.\n#### {item['gold']}", []
    (name, accepted), = item["gold"][0].items()
    return "", [dict(name=tool_name(name), arguments={k: v[0] for k, v in accepted.items() if v[0] != ""})]


def _wrong(item: dict) -> tuple[str, list[dict]]:
    """The reference answer with one value changed: another letter, the number plus one, a first argument no answer
    accepts."""
    text, calls = _reference(item)
    if item["suite"] == "mmlu_pro":
        return f"Reasoning.\nThe answer is ({MMLU_LETTERS[(MMLU_LETTERS.index(item['gold']) + 1) % 10]})", []
    if item["suite"] == "gsm8k":
        return f"Reasoning.\n#### {_number(item['gold']) + 1:g}", []
    args = dict(calls[0]["arguments"])
    if not args:
        return text, [dict(calls[0], name="no_such_function")]
    k = next(iter(args))
    args[k] = f"{args[k]}x" if isinstance(args[k], str) else ["x"] if isinstance(args[k], (list, dict)) else 987654.5
    return text, [dict(calls[0], arguments=args)]


def cmd_check() -> None:
    """Every grader passes its suite's reference answers and fails an empty one and one with a changed value. IFEval
    has no reference answer: its checker only has to import and fail an empty answer."""
    bad = 0
    for suite in ("mmlu_pro", "gsm8k", "bfcl"):
        items = load([suite])
        ok = sum(GRADERS[suite](i, *_reference(i)) for i in items)
        empty = sum(GRADERS[suite](i, "", []) for i in items)
        wrong = sum(GRADERS[suite](i, *_wrong(i)) for i in items)
        print(f"{suite}: reference {ok}/{len(items)}, empty answer {empty}/{len(items)}, "
              f"changed value {wrong}/{len(items)}")
        bad += (ok != len(items)) + (empty != 0) + (wrong != 0)
    items = load(["ifeval"])
    print(f"ifeval: grader runs, empty answer {sum(grade_ifeval(i, '', []) for i in items)}/{len(items)}")
    if bad:
        raise SystemExit(1)


# ------------------------------------------------------------------ eval

def ask(model: str, item: dict) -> dict:
    """The cached answer if there is one, else one request, cached on success."""
    cache = RES / "raw" / model / f"{item['id']}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    resp = llm.call(model, item["messages"], seed=llm.request_seed(model, item["id"]), tools=item.get("tools"))
    if not resp["error"]:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(resp))
    return resp


def grade_one(model: str, item: dict, resp: dict) -> dict:
    calls = (resp.get("usage") or {}).get("tool_calls") or []
    ok = not resp["error"] and GRADERS[item["suite"]](item, resp["text"], calls)
    u = resp.get("usage") or {}
    return dict(id=item["id"], suite=item["suite"], category=item.get("category"), model=model, correct=ok,
                error=resp["error"], finish_reason=u.get("finish_reason"),
                out_tokens=u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0),
                text=resp.get("text", "")[:2000], tool_calls=calls)


def cmd_eval(models: list[str], suites: list[str], concurrency: int) -> None:
    if not all(llm.is_self_hosted(m) for m in models):
        raise SystemExit(f"general.py asks {llm.VLLM_PREFIX}* routes only")
    items = load(suites)
    for model in models:
        t0, rows, errors = time.time(), [], 0
        print(f"{model}: {len(items)} items, settings {llm.request_settings(model)}", flush=True)
        with ThreadPoolExecutor(concurrency) as ex:
            futs = {ex.submit(ask, model, i): i for i in items}
            for f in as_completed(futs):
                rows.append(grade_one(model, futs[f], f.result()))
                errors = errors + 1 if rows[-1]["error"] else 0
                if errors >= pilot.STOP_AFTER_ERRORS:
                    for g in futs:
                        g.cancel()
                    raise SystemExit(f"{model}: {errors} errors in a row: {rows[-1]['error'][:200]}")
        order = {i["id"]: n for n, i in enumerate(items)}
        rows.sort(key=lambda r: order[r["id"]])
        RES.mkdir(parents=True, exist_ok=True)
        (RES / f"{model}.json").write_text(json.dumps(rows, indent=1))
        print(f"{model}: {len(rows)} answers in {time.time() - t0:.0f} s", flush=True)
    if os.environ.get("DECKFIX_ASKED"):  # tells modal_eval.sh the server is no longer needed, after every model
        Path(os.environ["DECKFIX_ASKED"]).touch()
    cmd_report(models)


def cmd_report(models: list[str]) -> None:
    lines = ["| model | suite | correct | answers cut by the cap | median output tokens |", "|---|---|---|---|---|"]
    for model in models:
        rows = json.loads((RES / f"{model}.json").read_text())
        for suite in sorted({r["suite"] for r in rows}):
            rs = [r for r in rows if r["suite"] == suite]
            toks = sorted(r["out_tokens"] for r in rs)
            lines.append(f"| {model} | {suite} | {sum(r['correct'] for r in rs)}/{len(rs)} "
                         f"({100 * sum(r['correct'] for r in rs) / len(rs):.1f}%) | "
                         f"{sum(r['finish_reason'] == 'length' for r in rs)} | {toks[len(toks) // 2]:,} |")
    md = "\n".join(lines) + "\n"
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"report_{'+'.join(models)}.md").write_text(md)
    print(md)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        cmd_fetch()
    elif cmd == "check":
        cmd_check()
    elif cmd in ("eval", "report"):
        p = argparse.ArgumentParser(prog=f"general.py {cmd}")
        p.add_argument("models", nargs="+")
        p.add_argument("--suites", default=",".join(SIZES))
        p.add_argument("--concurrency", type=int, default=64)
        a = p.parse_args(sys.argv[2:])
        cmd_eval(a.models, a.suites.split(","), a.concurrency) if cmd == "eval" else cmd_report(a.models)
    else:
        print(__doc__)
