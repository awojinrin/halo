"""Prompt construction and model calls (Gemini API; Gemma through the same API)."""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request

import numpy as np

from deck import summarized
from faults import CLASSES

SYSTEM = ("You are an expert reservoir simulation engineer. You review OPM Flow decks (ECLIPSE format) "
          "and fix them with minimal keyword-level edits.")

EDIT_SPEC = """Edit operations (JSON objects). Keywords are deck keywords; "occurrence" defaults to 1.
- {"op": "replace", "keyword": "ROCK", "body": "  250 4.5E-5 /"}       replace a keyword's data lines
- {"op": "scale", "keyword": "PORO", "factor": 0.9}                      multiply every number in the keyword
- {"op": "scale", "keyword": "SWOF", "factor": 0.8, "column": 2}         multiply one column of each data line
- {"op": "rename", "keyword": "OLDNAME", "new": "NEWNAME"}               rename a keyword
- {"op": "insert", "after": "GRID", "keyword": "INIT", "body": ""}       insert a keyword after another
- {"op": "delete", "keyword": "RPTRST", "occurrence": 1}                 delete a keyword
A "replace" body is every data line of the keyword, including the lone "/" that closes keywords with
several records (such as COMPDAT). Large arrays are shown summarized; edit them with "scale" or "replace"."""


def curves_table(s: dict | None, phases: str) -> str:
    if not s or "TIME" not in s:
        return "(no summary output)"
    t = np.asarray(s["TIME"])
    cols = ["FOPR", "FWCT" if "G" not in phases else "FGOR", "FPR", "WBHP:PROD", "WBHP:INJ"]
    cols = [c for c in cols if c in s]
    marks = sorted(set([0] + [int(np.searchsorted(t, d)) for d in np.arange(365, t[-1] + 1, 365)] + [len(t) - 1]))
    head = "day      " + " ".join(f"{c:>12}" for c in cols)
    rows = [f"{t[i]:<8.0f} " + " ".join(f"{s[c][i]:>12.5g}" for c in cols) for i in marks if i < len(t)]
    return "\n".join([head] + rows)


def build_prompt(case: dict) -> str:
    mode = case["mode"]
    task = ("The run below FAILED or stopped early. Find the cause and fix the deck." if mode == "repair" else
            "The run below completed without errors. Decide whether the deck is physically correct for the "
            "engineer's brief. Some decks are healthy: if this one is, return no edits. If it has a fault, fix it.")
    classes = ", ".join(list(CLASSES.values()) + ["healthy"])
    msgs = "\n".join(case["run"]["messages"][:25]) or "(none)"
    return f"""## Task
{task}
The deck has at most one fault, and it is in the deck, not in the brief. Make the smallest fix that restores
the physics the engineer intended. Do not shut wells or shorten the schedule.

## Engineer's brief
{case['brief']}

## Deck
```
{summarized(case['deck'])}```

## Run result
Exit status: {case['run']['rc']}. Simulated days: {case['run']['days']:.0f} of {case['run']['planned_days']:.0f}.
Errors and warnings from the run log:
{msgs}

Key results:
{curves_table(case['run'].get('summary'), case['phases'])}

## Fault classes
{classes}

## {EDIT_SPEC}

## Answer
Return only a JSON object:
{{"verdict": "healthy" or "faulty", "fault_class": "<one class from the list>", "diagnosis": "<one sentence>", "edits": [<edit operations>]}}
"""


def _post(model: str, body: dict, timeout: int = 600) -> dict:
    key = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


DAILY_CAP = "PerDay"  # marker in quota errors for a cap that only lifts at the daily reset


def call(model: str, prompt: str, retries: int = 1) -> dict:
    """One request, plus at most `retries` retry after a transient error. Never retries a daily cap.

    Every attempt is listed in the result's "attempts", because on a free tier failed attempts
    can count against the daily cap too.
    """
    gemma = model.startswith("gemma")
    body: dict = {"contents": [{"role": "user", "parts": [{"text": (SYSTEM + "\n\n" + prompt) if gemma else prompt}]}],
                  "generationConfig": {"maxOutputTokens": 32768}}
    if not gemma:
        body["systemInstruction"] = {"parts": [{"text": SYSTEM}]}
        body["generationConfig"]["responseMimeType"] = "application/json"
    attempts: list[str] = []
    error = "no attempt made"
    for attempt in range(retries + 1):
        t0 = time.time()
        try:
            resp = _post(model, body)
            text = "".join(p.get("text", "") for c in resp.get("candidates", [])[:1]
                           for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
            attempts.append("200")
            return dict(text=text, usage=resp.get("usageMetadata", {}), latency=round(time.time() - t0, 1),
                        error=None, attempts=attempts)
        except urllib.error.HTTPError as ex:
            raw = ex.read().decode(errors="replace")
            # keep which quota ran out and when to retry, not just the generic first line
            ids = sorted(set(re.findall(r'"quotaId":\s*"([^"]+)"', raw)))
            wait = re.findall(r'"retryDelay":\s*"([^"]+)"', raw)
            error = f"HTTP {ex.code}: " + raw[:200] + (f" | quota: {', '.join(ids)}" if ids else "") + (
                f" | retry in {wait[0]}" if wait else "")
            attempts.append(f"{ex.code}" + (f" {','.join(ids)}" if ids else ""))
            if DAILY_CAP in error or ex.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError) as ex:
            error = str(ex)
            attempts.append("timeout/network")
        if attempt < retries:
            time.sleep(60)  # one patient retry clears a per-minute limit or a brief overload
    return dict(text="", usage={}, latency=0, error=error, attempts=attempts)


def parse_answer(text: str) -> dict:
    t = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < 0:
        return dict(verdict=None, fault_class=None, diagnosis=None, edits=[], parse_error="no JSON object")
    try:
        a = json.loads(t[i:j + 1])
    except json.JSONDecodeError as ex:
        return dict(verdict=None, fault_class=None, diagnosis=None, edits=[], parse_error=str(ex))
    edits = a.get("edits") or []
    if not isinstance(edits, list):
        edits = []
    return dict(verdict=a.get("verdict"), fault_class=a.get("fault_class"), diagnosis=a.get("diagnosis"),
                edits=[e for e in edits if isinstance(e, dict)], parse_error=None)
