"""Prompt construction and model calls: the Gemini API (Gemma too) and OpenAI-compatible endpoints."""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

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
    # the hard tier holds decks with two faults, so its wording allows several (and never says how many)
    scope = ("The deck may have more than one fault; every fault is in the deck, not in the brief. Fix all of them "
             "with the smallest edits that restore\nthe physics the engineer intended." if case.get("tier") == "hard" else
             "The deck has at most one fault, and it is in the deck, not in the brief. Make the smallest fix that "
             "restores\nthe physics the engineer intended.")
    fault_class = ('"<one class from the list, or a list of classes if there is more than one fault>"'
                   if case.get("tier") == "hard" else '"<one class from the list>"')
    return f"""## Task
{task}
{scope} Do not shut wells or shorten the schedule.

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
{{"verdict": "healthy" or "faulty", "fault_class": {fault_class}, "diagnosis": "<one sentence>", "edits": [<edit operations>]}}
"""


MAX_OUTPUT_TOKENS = 32768


@dataclass(frozen=True)
class Endpoint:
    """An OpenAI-compatible chat-completions endpoint."""
    base_url: str
    model: str
    key_env: str            # env var holding the key; the key is never stored or logged
    extra: dict = field(default_factory=dict)  # provider-specific request fields
    key_required: bool = True
    price: tuple[float, float, float] | None = None  # USD per 1M input, cached input, output tokens
    limit_field: str = "max_tokens"  # OpenAI's reasoning models take max_completion_tokens


# Base Nemotron 3.5 Lightning in thinking mode, sampled as NVIDIA's model card recommends. Unbounded thinking
# can use the whole output cap without answering; NVIDIA's endpoint takes its sample budget, leaving room for the JSON.
LIGHTNING_SAMPLING = {"temperature": 1.0, "top_p": 0.95}
REASONING_BUDGET = 16384
OPENROUTER = "https://openrouter.ai/api/v1"
# OpenRouter reports each request's cost in its usage when asked; the cost estimate and the stop read it
OPENROUTER_COST = {"usage": {"include": True}}
ENDPOINTS = {
    # OpenRouter, pinned to BF16 providers so the baseline matches the BF16 checkpoint that gets trained.
    # Its BF16 providers do not enforce reasoning.max_tokens for this model, so no budget is sent.
    "nemotron-3.5-lightning": Endpoint(
        "https://openrouter.ai/api/v1", "nvidia/nemotron-3.5-lightning", "OPENROUTER_API_KEY",
        {**LIGHTNING_SAMPLING, "reasoning": {"enabled": True}, "provider": {"quantizations": ["bf16"]},
         **OPENROUTER_COST}),
    "nemotron-3.5-lightning-nothink": Endpoint(
        "https://openrouter.ai/api/v1", "nvidia/nemotron-3.5-lightning", "OPENROUTER_API_KEY",
        {**LIGHTNING_SAMPLING, "reasoning": {"enabled": False}, "provider": {"quantizations": ["bf16"]},
         **OPENROUTER_COST}),
    # NVIDIA's free trial endpoint (build.nvidia.com); serves the NVFP4 checkpoint
    "nemotron-3.5-lightning-nim": Endpoint(
        "https://integrate.api.nvidia.com/v1", "nvidia/nemotron-3.5-lightning-30b-a3b", "NVIDIA_API_KEY",
        {**LIGHTNING_SAMPLING, "chat_template_kwargs": {"enable_thinking": True}, "reasoning_budget": REASONING_BUDGET}),
}
ENDPOINTS |= {
    # Open peers, sampled like base Lightning, on the highest-precision providers listed: no Qwen3.6 provider serves
    # BF16, so FP8. Qwen gets Lightning's 16k thinking budget; GPT-OSS bounds its reasoning by effort instead.
    "qwen3.6-35b-a3b": Endpoint(
        OPENROUTER, "qwen/qwen3.6-35b-a3b", "OPENROUTER_API_KEY",
        {**LIGHTNING_SAMPLING, "reasoning": {"enabled": True, "max_tokens": REASONING_BUDGET},
         "provider": {"quantizations": ["fp8"]}, **OPENROUTER_COST}),
    "gpt-oss-120b": Endpoint(
        OPENROUTER, "openai/gpt-oss-120b", "OPENROUTER_API_KEY",
        {**LIGHTNING_SAMPLING, "reasoning": {"effort": "high"}, "provider": {"quantizations": ["bf16"]},
         **OPENROUTER_COST}),
    # The frontier reference, hard tier only. Reasoning models take no sampling settings.
    "gpt-6.2-astra": Endpoint(
        "https://api.openai.com/v1", "gpt-6.2-astra", "OPENAI_API_KEY", {"reasoning_effort": "medium"},
        price=(8.0, 0.4, 40.0), limit_field="max_completion_tokens"),
}
VLLM_PREFIX = "vllm-"  # vllm-<served-model-name>: a vLLM server at VLLM_BASE_URL (Modal, or a local trained model)
NOTHINK = "-nothink"   # vllm-<served-model-name>-nothink: the same server with thinking off
SEED_SEP = "@"         # <model>@<seed>: every request carries a sampling seed derived from the run seed


def split_seed(model: str) -> tuple[str, int | None]:
    """A model name and its run seed: `vllm-x-nothink@7` is ("vllm-x-nothink", 7), `vllm-x` is ("vllm-x", None)."""
    name, sep, seed = model.partition(SEED_SEP)
    return name, int(seed) if sep else None


def request_seed(model: str, key: str) -> int | None:
    """The sampling seed of one request, or None without a run seed: the run seed hashed with the case or item id, so
    each request draws its own stream and a rerun with the same seed draws the same ones."""
    _, seed = split_seed(model)
    if seed is None:
        return None
    return int.from_bytes(hashlib.sha256(f"{seed}:{key}".encode()).digest()[:4], "big") >> 1


def is_self_hosted(model: str) -> bool:
    """A route on our own vLLM server: no quota or daily cap, so its requests may run concurrently."""
    return model.startswith(VLLM_PREFIX)


def find_endpoint(model: str) -> Endpoint | None:
    """The OpenAI-compatible endpoint for a model name, or None for a Gemini API model."""
    model = split_seed(model)[0]
    if model in ENDPOINTS:
        return ENDPOINTS[model]
    if model.startswith("gemini") and os.environ.get("GEMINI_VIA_OPENROUTER") == "1":
        # the same Gemini model through OpenRouter's paid Google endpoints, Vertex first; JSON mode as in the
        # native call. For prompts the free AI Studio tier keeps refusing with 503.
        return Endpoint(OPENROUTER, f"google/{model}", "OPENROUTER_API_KEY",
                        {"response_format": {"type": "json_object"},
                         "provider": {"order": ["google-vertex", "google-ai-studio"]}, **OPENROUTER_COST})
    if is_self_hosted(model):
        served = model[len(VLLM_PREFIX):]
        thinking = ({"chat_template_kwargs": {"enable_thinking": False}} if served.endswith(NOTHINK) else
                    # the budget is enforced by the server's reasoning parser on Model Runner V2
                    {"chat_template_kwargs": {"enable_thinking": True}, "thinking_token_budget": REASONING_BUDGET})
        return Endpoint(os.environ.get("VLLM_BASE_URL", "http://localhost:8000/v1"), served.removesuffix(NOTHINK),
                        "VLLM_API_KEY", {**LIGHTNING_SAMPLING, **thinking}, key_required=False)
    return None


def request_settings(model: str) -> dict:
    """The sampling and thinking fields every request for a model carries, recorded beside its results."""
    ep = find_endpoint(model)
    if ep is None:
        return dict(route="gemini-api", model=model, maxOutputTokens=MAX_OUTPUT_TOKENS,
                    sampling="API default", responseMimeType=None if model.startswith("gemma") else "application/json")
    seed = split_seed(model)[1]
    return {"route": "vllm" if is_self_hosted(model) else ep.base_url, "model": ep.model,
            ep.limit_field: MAX_OUTPUT_TOKENS, **ep.extra, **({"run_seed": seed} if seed is not None else {})}


def cost_usd(model: str, usage: dict) -> float | None:
    """What one answer cost: OpenRouter's reported cost, else the endpoint's list price; None when unpriced
    (the Gemini free tier, our own server)."""
    raw = usage.get("openai") or {}
    if raw.get("cost") is not None:
        return float(raw["cost"])
    ep = find_endpoint(model)
    if ep is None or ep.price is None or not raw:
        return None
    cached = (raw.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    p_in, p_cached, p_out = ep.price
    return ((raw.get("prompt_tokens", 0) - cached) * p_in + cached * p_cached
            + raw.get("completion_tokens", 0) * p_out) / 1e6


class _FollowPolling(urllib.request.HTTPRedirectHandler):
    """Modal's web proxy answers a request older than 150 s with a 303 to a result URL, and again each 150 s until the
    answer is ready; urllib's default stops after 4 repeats of one URL, failing any request longer than 750 s."""
    max_repeats = 100
    max_redirections = 100


_OPENER = urllib.request.build_opener(_FollowPolling)


# Seconds a request may wait with no bytes before it is retried. Behind Modal's proxy every response (the answer or a
# 303) comes within 150 s, so modal_eval.sh sets 200; a server with no proxy can be silent for a whole long answer.
HTTP_TIMEOUT_S = int(os.environ.get("DECKFIX_HTTP_TIMEOUT_S", "600"))


def _post(url: str, body: dict, headers: dict, timeout: int = HTTP_TIMEOUT_S) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with _OPENER.open(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _gemini_request(model: str, prompt: str) -> tuple[str, dict, dict]:
    gemma = model.startswith("gemma")
    body: dict = {"contents": [{"role": "user", "parts": [{"text": (SYSTEM + "\n\n" + prompt) if gemma else prompt}]}],
                  "generationConfig": {"maxOutputTokens": MAX_OUTPUT_TOKENS}}
    if not gemma:
        body["systemInstruction"] = {"parts": [{"text": SYSTEM}]}
        body["generationConfig"]["responseMimeType"] = "application/json"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    return url, body, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}


def _gemini_answer(resp: dict) -> tuple[str, dict, str]:
    text = "".join(p.get("text", "") for c in resp.get("candidates", [])[:1]
                   for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
    return text, resp.get("usageMetadata", {}), ""


def _openai_request(ep: Endpoint, messages: list[dict], seed: int | None,
                    tools: list[dict] | None) -> tuple[str, dict, dict]:
    key = os.environ.get(ep.key_env)
    if ep.key_required and not key:
        raise SystemExit(f"{ep.key_env} is not set: export it before asking {ep.model} at {ep.base_url}.")
    body = {"model": ep.model, ep.limit_field: MAX_OUTPUT_TOKENS, **ep.extra, "messages": messages,
            **({"seed": seed} if seed is not None else {}), **({"tools": tools} if tools else {})}
    return ep.base_url.rstrip("/") + "/chat/completions", body, ({"Authorization": f"Bearer {key}"} if key else {})


THINK_RE = re.compile(r"<think>.*?</think>", re.S)


def _tool_calls(msg: dict) -> list[dict]:
    """The message's parsed tool calls as {"name", "arguments"}; arguments that are not a JSON object stay a string."""
    calls = []
    for c in msg.get("tool_calls") or []:
        fn = c.get("function") or {}
        try:
            args = json.loads(fn.get("arguments") or "{}")
        except json.JSONDecodeError:
            args = fn.get("arguments")
        calls.append(dict(name=fn.get("name"), arguments=args))
    return calls


def _openai_answer(resp: dict) -> tuple[str, dict, str]:
    """The answer text, its usage in the Gemini usage keys the reports read (raw usage kept under "openai", the
    parsed tool calls under "tool_calls"), and its reasoning text: the reasoning field vLLM's parser or OpenRouter
    fills, else a <think> block left in the content."""
    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    content = msg.get("content") or ""
    text = THINK_RE.sub("", content)
    inline = THINK_RE.search(content)
    reasoning = (msg.get("reasoning_content") or msg.get("reasoning")
                 or (inline.group(0)[len("<think>"):-len("</think>")] if inline else ""))
    u = resp.get("usage") or {}
    thoughts = (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
    # finish_reason "length" means the token cap cut the answer, usually mid-thought with no JSON yet
    usage = dict(promptTokenCount=u.get("prompt_tokens", 0), thoughtsTokenCount=thoughts,
                 candidatesTokenCount=u.get("completion_tokens", 0) - thoughts,
                 finish_reason=choice.get("finish_reason"), provider=resp.get("provider"), openai=u,
                 tool_calls=_tool_calls(msg))
    return text, usage, reasoning


DAILY_CAP = "PerDay"  # marker in quota errors for a cap that only lifts at the daily reset


def call(model: str, prompt: str | list[dict], retries: int = 1, seed: int | None = None,
         tools: list[dict] | None = None) -> dict:
    """One request, plus at most `retries` retry after a transient error. Never retries a daily cap.

    A string prompt is a deck case, sent under the repair system prompt; a list is the whole conversation, for
    OpenAI-compatible routes only, as are seed and tools. Every attempt is listed in the result's "attempts", because
    on a free tier failed attempts can count against the daily cap too.
    """
    ep = find_endpoint(model)
    if ep is None and (not isinstance(prompt, str) or seed is not None or tools):
        raise SystemExit(f"{model}: a conversation, a seed or tools need an OpenAI-compatible route")
    messages = ([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
                if isinstance(prompt, str) else prompt)
    url, body, headers = _openai_request(ep, messages, seed, tools) if ep else _gemini_request(model, prompt)
    answer = _openai_answer if ep else _gemini_answer
    attempts: list[str] = []
    error = "no attempt made"
    for attempt in range(retries + 1):
        t0 = time.time()
        try:
            text, usage, reasoning = answer(_post(url, body, headers))
            attempts.append("200")
            return dict(text=text, usage=usage, latency=round(time.time() - t0, 1), error=None, attempts=attempts,
                        route=ep.base_url if ep else "gemini-api", **({"reasoning": reasoning} if reasoning else {}))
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
        # URLError and timeouts, and a connection the proxy drops mid-request (RemoteDisconnected, a reset)
        except (OSError, http.client.HTTPException) as ex:
            error = f"{type(ex).__name__}: {ex}"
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
