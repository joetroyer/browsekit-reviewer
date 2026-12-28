# Test BrowseKit

Read the [benchmark report](REPORT.md). Clone this repository or use Code → Download ZIP, then open a terminal in its directory. The first two checks run on a separate computer. The last two require the indicated local services.

## 1. Recount scores and replay a known failure

Requires Python 3 only. Run each command from this directory.

```sh
python3 check_scores.py
python3 replay.py control.jsonl floor 41
python3 replay.py control.jsonl unsafe 41
```

The recount should print **93, 94, 89**. It recomputes totals from 300 exported task-level grades. The per-task evidence decisions came from the original reviewers. For the two replays, look at the last line. The settled reader returns **Exact rows True**. The early reader returns **Exact rows False**, with the missing or unexpected rows printed above. Each replay regrades saved rows against the seed's expected ledger.

## 2. Run a fresh browser test on your own Mac

Install Google Chrome and Python 3.12 or newer. This exercise runs two scripted readers against a local synthetic ledger in fresh Chrome contexts. No model, API credentials, or account are required.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python bench.py floor unsafe --seed 811 --pairs 1 > fresh.jsonl
.venv/bin/python report.py fresh.jsonl
```

Expected exact runs are **floor 1/1** and **unsafe 0/1**. The unsafe reader intentionally acts before balances settle. Change the seed to generate different amounts and delays. Each output record contains expected rows, actual rows, actions, time, and pass status.

## 3. Compare Qwen through Playwright MCP and screenshots

Use the same Mac setup, Node 20+ with npm, and access to the project's Qwen3.8-Flash-Next endpoint at 127.0.0.1:18888. The endpoint requires the configured host or its authorized tunnel. Confirm availability before starting.

```sh
curl -fsS http://127.0.0.1:18888/v1/models
npm ci --ignore-scripts
.venv/bin/python bench.py mcp screen --seed 911 --pairs 5 > qwen-paired.jsonl
.venv/bin/python report.py qwen-paired.jsonl
```

Both methods receive the same five ledgers. Compare **Exact runs** first, followed by task median and calls. Preserve failed rows. This tests an MCP interface and screenshot observation on a known workflow. The larger browser-agent comparison in the report also required planning and recovery.

## 4. Give frozen Reader 15 a new public question

This test requires access to the configured BrowseKit checkout, its Chromium runtime, Tesseract on PATH, and the local Qwen service. The kit includes the launcher. The model and research checkout live on the project host. Run from this repository on that host. The current benchmark uses the same model endpoint; wait for the three blind runs and their grading to finish before adding load.

```sh
checkout=/path/to/browser-use-tests
BROWSEKIT_HOSTS=example.org "$checkout/.models/browsekit/bin/python" try_reader15.py \
  "$checkout" https://example.org/ "What is this domain intended for?" --image evidence.png
```

A claim includes the source URL, answer, quote, and context. If a pixel witness was used, the launcher saves it at the specified unused filename. A stop returns its status and reason when available. To test transfer, choose a different public site and set BROWSEKIT_HOSTS to its exact starting hostname. Keep the expected answer outside the prompt. Write down your question and expected source before the run. Give one point only if the answer matches and the returned evidence establishes the right subject and conditions. Count a stop as zero; keep each first attempt. The example.org question is a smoke test. The previously published 300-site evaluation is the stronger reliability measurement.

For the original Reader 14 audit from the configured checkout, run `.models/browsekit/bin/python -B -m real20.tide_verdict fourteenth` from its root. Reader 15's per-set summaries will be under `results/real20/tide/fifteenth/set{1,2,3}/summary.json` after grading.
