# BrowseKit browser benchmark

## Why we built BrowseKit

The project started with payout reconciliation. A browser agent had to refresh a stale ledger, read both pages, and return the exact account IDs, statuses, and balances. An early finish could produce a plausible but incorrect ledger. We first asked whether giving local Qwen a structured browser interface would help.

### The original Qwen test, with and without Playwright MCP

Same local Qwen3.8-Flash-Next, same five synthetic ledgers, alternating order. Both paths had a controller that waited for the page to settle. Qwen chose the actions and transcribed the rows.

| What Qwen saw | Verified ledgers | Correct actions | Median job | Median decision | Total tokens |
|---|---:|---:|---:|---:|---:|
| Screenshot, without MCP | 5/5 | 15/15 | 4.281 s | 1.449 s | 10,498 |
| Playwright MCP accessibility snapshot | 5/5 | 15/15 | 4.051 s | 1.084 s | 8,120 |

MCP saved 230 ms per job at the median and used about 23% fewer tokens. Both methods returned every row correctly. Five pairs establish feasibility; the sample and browser startup differences leave the speed advantage uncertain. Reproduce this table with `python3 report.py evidence/qwen-payout-pairs.jsonl`. [Paired run records](evidence/qwen-payout-pairs.jsonl)

### Where Qwen struggled

When the agent had to plan its own steps, recover from changes, and deliver the result, local Qwen with **Browser Use 1.0.12 passed 4/14** (28.6%, median **40.56 s**). **Stagehand 3.7.5 with the same Qwen passed 3/14** (21.4%, median **21.98 s**). The test covered seven workflows on original and changed layouts, with a nine-request budget. Browser Use got both payout reconciliations right but failed both trade exports, both coupon comparisons, and both backtest-and-restore jobs. Each agent also reported success once when the independent checks failed. [Per-task outcomes](evidence/qwen-native-outcomes.json)

That is why BrowseKit checks browser effects: did the correct CSV download, did the setting return to its original value, and does the final answer match the page? The 14-task native-agent test used different tasks and scoring from the five-ledger MCP comparison. An equivalent 14-task run toggling only MCP remains unmeasured.

## What happened when we changed the decision model

**Original head-to-head: local Qwen completed 90/140 jobs (64.3%). Hosted TypeSafe Jev completed 116/140 (82.9%).** Both chose actions on the same seven synthetic browser workflows, with 20 trials per workflow. Jev finished 26 more jobs, an 18.6 percentage-point lead. Median time per model decision was **153 ms for Qwen and 127 ms for Jev** (95th percentile: 315 ms and 181 ms, respectively).

| Workflow | Qwen verified | Jev verified | Both succeeded | Qwen median job time | Jev median job time |
|---|---:|---:|---:|---:|---:|
| Reconcile a payout ledger | 20/20 | 20/20 | 20 | 1,116 ms | 1,097 ms |
| Run a backtest and restore settings | 0/20 | 20/20 | 0 | — | — |
| Read a dashboard | 20/20 | 16/20 | 16 | 976 ms | 892 ms |
| Export trades | 10/20 | 20/20 | 10 | 963 ms | 883 ms |
| Compare coupons | 0/20 | 0/20 | 0 | — | — |
| Recover a session | 20/20 | 20/20 | 20 | 877 ms | 516 ms |
| Enter text in the intended window | 20/20 | 20/20 | 20 | 329 ms | 302 ms |
| **Total** | **90/140** | **116/140** | **86** | | |

Job medians cover the same seeds where both models finished correctly. The largest time difference was session recovery: Jev finished 361 ms sooner at the median. For payouts, the difference was 19 ms. Dashes indicate zero shared successes.

**When would you use it?** Suppose you need a trade CSV. A model can click Export and say it finished. BrowseKit can check that the file exists and contains the expected rows. In the original comparison, Qwen completed 10 of 20 exports and Jev completed all 20. In a separate follow-up on fresh seeds across the same seven workflows, **Qwen with completion checks reached 140/140 at a median of 1.427 seconds per job**. It finished 93 jobs without corrective intervention, and the controller corrected 47. That follow-up measures the whole system. A matched Jev run with the same completion checks is unmeasured.

For unfamiliar public websites, a separate test asks whether a reader can find and substantiate an answer. Reader 14 scored **93/100, 94/100, and 89/100**. Frozen Reader 15 scored **89/100, 85/100, and 84/100** on three different fresh sets (258/300). Its terminal screenshot fallback added zero verified answers and zero new unsupported claims across those 300 assignments. On those same recorded browser routes, disabling the fallback leaves the scores at **89, 85, and 84**. The hosted comparison above covers the synthetic workflows only. [Benchmark details](REPORT.md)

## What did Qwen score without each change?

| Use case | Baseline | With the change | How to interpret the comparison |
|---|---|---|---|
| Seven known browser workflows | Qwen without completion checks: **90/140 (64.3%)** | Qwen with completion checks: **140/140 (100%)**, median **1.427 s/job** | Same workflow families, different seeds. On the guarded run, 93 jobs finished unaided and 47 needed a correction. |
| Public-site navigation | Qwen alone: **33/50**, median **3.44 s/job** | Jev + Qwen: **34/50**, median **2.81 s/job** | Same 50 assignments. The hybrid gained three and lost two. Total seconds per verified pass, including failures, fell from **6.26 to 5.06**. |
| Desktop browser interaction | Native DeskDive + Qwen: **7/14**, median **13.1 s/job** | DeskDive + Qwen choosing from observed browser controls: **12/14**, median **3.1 s/job** | Same original and changed fixtures. The adapter changed observation, action selection, and pacing together. |

The 90/140 baseline already gave Qwen a browser controller. Native DeskDive is the closest measured comparison here for how Qwen handled these desktop tasks without our shared-control adapter. A standalone OpenAI Skydive score on the same fixtures is still unknown.

## Try it yourself

Read the [benchmark report](REPORT.md). Clone this repository or use Code → Download ZIP, then open a terminal in its directory. The first two checks run on a separate computer. The last two require the indicated local services.

## 1. Recount scores and replay a known failure

Requires Python 3 only. Run each command from this directory.

```sh
python3 check_scores.py 14
python3 check_scores.py 15
python3 replay.py control.jsonl floor 41
python3 replay.py control.jsonl unsafe 41
```

The recounts should print **93, 94, 89** and **89, 85, 84** from 300 exported task-level grades per reader. The per-task evidence decisions came from the original reviewers. For the two replays, look at the last line. The settled reader returns **Exact rows True**. The early reader returns **Exact rows False**, with the missing or unexpected rows printed above. Each replay regrades saved rows against the seed's expected ledger.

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
