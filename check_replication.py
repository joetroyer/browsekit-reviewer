"""Regrade the contributor's payout records and reproduce the paired comparison."""
import json
from collections import Counter
from math import ceil
from pathlib import Path
from statistics import median

from grader import expected, grade

DATA = Path(__file__).parent / "evidence/BrowseKit-results.jsonl"
ACTIONS = {"Previous batch": "Refresh", "Current page 1 of 2": "Next", "Current page 2 of 2": "Done"}


def main():
    rows = [json.loads(line) for line in DATA.read_text().splitlines()]
    trials = Counter((r["model"], r["batch"], r["mode"], r["seed"]) for r in rows)
    if len(trials) != 102 or max(trials.values()) != 1:
        raise ValueError("Expected 102 distinct model/batch/interface/seed records")
    for r in rows:
        passed = grade(r["seed"], r["actual"]) and r["stale_actions"] == 0
        if r["expected"] != expected(r["seed"]) or passed != r["passed"]:
            raise ValueError(f"Grade mismatch for {r['model']} {r['batch']} {r['mode']} {r['seed']}")
    print(f"Regraded {len(rows)} records. All recorded outcomes agree.")
    for mode in ("mcp", "screen"):
        paired = [r for r in rows if r["model"] == "DeepSeek V4.1 Flash 1214 · TP4"
                  and r["batch"] in ("paired", "paired15") and r["mode"] == mode]
        if sorted(r["seed"] for r in paired) != list(range(911, 931)):
            raise ValueError(f"Incomplete or duplicate paired seeds for {mode}")
        times = sorted(r["ms"] / 1000 for r in paired)
        events = [e for r in paired for e in r["events"]]
        correct = sum(e["action"] == ACTIONS.get(e["state"]) for e in events)
        print(f"{mode}: {sum(r['passed'] for r in paired)}/20 exact, {correct}/{len(events)} correct actions, "
              f"job median {median(times):.2f} s, p95 {times[ceil(.95*len(times))-1]:.2f} s, "
              f"decision median {median(e['decision_ms'] for e in events):.0f} ms, "
              f"{sum(r['tokens'] for r in paired):,} reported tokens")


if __name__ == "__main__":
    main()
