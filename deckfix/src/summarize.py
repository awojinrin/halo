"""Compare models across eval_*.json files: one table, per-class breakdown, cost."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results"


def main(models: list[str]) -> None:
    raw = {m: json.loads((RES / f"eval_{m}.json").read_text()) for m in models}
    # cases that hit an API error have no answer: leave them out of every rate
    data = {m: [r for r in rows if not r["api_error"]] for m, rows in raw.items()}
    out = ["| Metric | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
    out.append("| Cases answered | " + " | ".join(f"{len(data[m])}/{len(raw[m])}" for m in models) + " |")

    def row(label, fn):
        out.append(f"| {label} | " + " | ".join(fn(data[m]) for m in models) + " |")

    def frac(rows, key):
        return f"{sum(bool(r[key]) for r in rows)}/{len(rows)}" if rows else "-"

    g = lambda rows, grp: [r for r in rows if r["group"] == grp]
    row("Silent faults: valid fix (one shot)", lambda rs: frac(g(rs, "silent"), "valid"))
    row("Silent faults: edited, ran, still wrong", lambda rs: f"{sum(bool(r['answer']['edits']) and r['grade']['ran_but_wrong'] for r in g(rs, 'silent'))}/{len(g(rs, 'silent'))}")
    row("Silent faults: called healthy", lambda rs: f"{sum(r['answer']['verdict'] == 'healthy' for r in g(rs, 'silent'))}/{len(g(rs, 'silent'))}")
    row("Silent faults: right class", lambda rs: frac(g(rs, "silent"), "class_correct"))
    row("Pilot-found silent faults: valid fix", lambda rs: frac(g(rs, "silent_found"), "valid"))
    row("Crash faults: valid fix", lambda rs: frac(g(rs, "crash"), "valid"))
    row("Healthy decks: false alarms", lambda rs: frac(g(rs, "healthy"), "false_alarm"))
    row("API errors / unparseable answers", lambda rs: f"{sum(bool(r['api_error']) for r in rs)} / {sum(bool(r['answer'].get('parse_error')) and not r['api_error'] for r in rs)}")
    row("Tokens in / out (answered)", lambda rs: f"{sum(r['usage'].get('promptTokenCount', 0) for r in rs)//1000}k / "
        f"{sum(r['usage'].get('candidatesTokenCount', 0) + r['usage'].get('thoughtsTokenCount', 0) for r in rs)//1000}k")
    print("\n".join(out))

    print("\nPer silent class (valid / n):")
    for m in models:
        per = defaultdict(lambda: [0, 0])
        for r in data[m]:
            if r["group"] in ("silent", "silent_found"):
                per[r["truth"]][0] += r["valid"]
                per[r["truth"]][1] += 1
        print(f"  {m}: " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(per.items())))

    print("\nFailures (silent, both groups):")
    for m in models:
        for r in data[m]:
            if r["group"] in ("silent", "silent_found") and not r["valid"]:
                gr = r["grade"]
                err = f"{gr['ref_max_err']:.2f}" if gr.get("ref_max_err") is not None else "-"
                print(f"  {m} {r['id']}: said {r['answer'].get('verdict')}/{r['answer'].get('fault_class')}; runs={gr['gate_runs']} "
                      f"ref_err={err} edits={[(e.get('op'), e.get('keyword')) for e in r['answer']['edits']]} :: {(r['answer'].get('diagnosis') or r['answer'].get('parse_error') or '')[:150]}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["gemini-3.8-flash", "gemma-4-26b-a4b-it"])
