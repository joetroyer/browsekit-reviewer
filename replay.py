"""Regrade a recorded synthetic extraction without contacting any model."""

import json
import sys
from pathlib import Path

from grader import grade

path, method, seed = sys.argv[1:]
record = next(
    r
    for r in map(json.loads, Path(path).read_text().splitlines())
    if r["mode"] == method and r["seed"] == int(seed)
)
rows = []
for i, event in enumerate(record["events"]):
    print(event["at_ms"], event["state"], event["action"], event["rows"])
    for row in event["rows"]:
        if i == 2 and row in record["events"][1]["rows"]:
            continue
        rows.append(row)
assert rows == record["actual"]
print("Missing", [r for r in record["expected"] if r not in rows])
print("Unexpected", [r for r in rows if r not in record["expected"]])
print("Exact rows", grade(int(seed), rows), "Recorded error", record.get("error"))
