import json
import math
import statistics
import sys
from pathlib import Path

from grader import grade

runs = [
    json.loads(line)
    for path in sys.argv[1:]
    for line in Path(path).read_text().splitlines()
]


def p95(xs):
    return sorted(xs)[math.ceil(0.95 * len(xs)) - 1]


def stats(xs):
    return f"{statistics.median(xs):.0f} / {p95(xs):.0f}" if xs else "—"


print(
    "| Method | Exact runs | Task ms p50 / p95 | Decision ms p50 / p95 | Correct actions | Calls | Tokens | Stale steps | Timeouts |"
)
print("|---|---|---|---|---|---|---|---|---|")
for mode in sorted({r["mode"] for r in runs}):
    group = [r for r in runs if r["mode"] == mode]
    events = [e for r in group for e in r["events"]]
    for r in group:
        assert not r["passed"] or grade(r["seed"], r["actual"])
    correct = sum(
        e["action"]
        == {
            "Previous batch": "Refresh",
            "Current page 1 of 2": "Next",
            "Current page 2 of 2": "Done",
        }.get(e["state"])
        for e in events
    )

    def total(key, group=group):
        return sum(r[key] for r in group)

    timeouts = sum("timeout" in r.get("error", "").lower() for r in group)
    print(
        f"| {mode} | {total('passed')}/{len(group)} | {stats([r['ms'] for r in group])} | "
        f"{stats([e['decision_ms'] for e in events])} | {correct}/{len(events)} | "
        f"{total('calls')} | {total('tokens')} | {total('stale_actions')} | {timeouts} |"
    )
print()
for a, b in [("screen", "mcp"), ("screen", "indexed")]:
    paired = {
        m: {r["seed"]: r["ms"] for r in runs if r["passed"] and r["mode"] == m}
        for m in [a, b]
    }
    seeds = paired[a].keys() & paired[b].keys()
    if seeds:

        def median(m, paired=paired, seeds=seeds):
            return statistics.median(paired[m][s] for s in seeds)

        print(
            f"On {len(seeds)} matched successes, {a} took {median(a) / median(b):.2f}× the median time of {b}."
        )
