# BrowseKit · Can you trust the browser agent’s “done”?

If you reconcile payouts, a spreadsheet full of yesterday’s balances can look just as complete as one filled with today’s. If you ask for a trade export, a click on **Download** looks successful even when no CSV arrives. Someone still has to check the work before using it.

**BrowseKit puts that check inside the workflow.** For an export, success means the file exists and its rows match the requested trades. For a public research question, the answer has to come with a passage or screenshot that supports the subject, value, and conditions. That gives the person receiving the work something they can inspect.

We saw the difference on seven known workflows. Local Qwen originally finished **90 of 140** jobs. On fresh seeds, Qwen with completion checks finished **140 of 140**; the controller corrected 47 jobs along the way. Unfamiliar websites are harder: the latest reader verified **258 of 300** answers and fell short of the per-set target. This repository shows both results, the failures behind them, and how to reproduce the scoring.

[See the original Qwen test](#the-original-qwen-test-with-and-without-playwright-mcp) · [See the blind results](#how-well-does-it-transfer-to-unfamiliar-websites) · [Run the tests](#try-it-yourself)

## Run the expanded workflow suite locally

[Download the expanded workflow kit (ZIP)](https://raw.githubusercontent.com/joetroyer/browsekit-reviewer/main/kits/BrowseKit-workflow-kit.zip). Extract it and open a terminal in the extracted directory. The included README has the Python 3.12, Chrome and local model setup for Windows, Linux and macOS.

The default batch runs **120 jobs** across six workflows: payout reconciliation, backtest settings restoration, dashboard reading, trade CSV export, coupon comparison and session recovery. On a Mac, the optional native window-focus task brings the batch to 140 jobs. These jobs use indexed action choices and completion checks. The payout MCP/screenshot comparison has its own runner and scores.

With the included requirements installed and the Python environment active, substitute your local endpoint port and exact deployed model ID. Run one seed to check setup, then run the comparison:

```sh
python run_local_workflows.py --port 18888 --model YOUR_MODEL_ID --seed 276000 --pairs 1 --output smoke.jsonl
python run_local_workflows.py --port 18888 --model YOUR_MODEL_ID --seed 276001 --pairs 20 --output results.jsonl
```

For a hardware comparison, use the same seeds and workflows on both systems. Return the entire `results.jsonl` including failures, with the model ID, quantization, GPU count, inference runtime and version. The per-attempt records include elapsed time, controller corrections and the observed result.

## Why we built BrowseKit

The project started with payout reconciliation. A browser agent had to refresh a stale ledger, read both pages, and return the exact account IDs, statuses, and balances. An early finish could produce a plausible but incorrect ledger. We first asked whether giving local Qwen a structured browser interface would help.

### The original Qwen test, with and without Playwright MCP

Same local Qwen3.8-Flash-Next, same five synthetic ledgers, alternating order. Both paths had a controller that waited for the page to settle. Qwen chose the actions and transcribed the rows.

| What Qwen saw | Verified ledgers | Correct actions | Median job | Median decision | Total tokens |
|---|---:|---:|---:|---:|---:|
| Screenshot, without MCP | 5/5 | 15/15 | 4.281 s | 1.449 s | 10,498 |
| Playwright MCP accessibility snapshot | 5/5 | 15/15 | 4.051 s | 1.084 s | 8,120 |

MCP saved 230 ms per job at the median and used about 23% fewer tokens. Both methods returned every row correctly. Five pairs establish feasibility; the sample and browser startup differences leave the speed advantage uncertain. Reproduce this table with `python3 report.py evidence/qwen-payout-pairs.jsonl`. [Paired run records](evidence/qwen-payout-pairs.jsonl)

### Four local deployments on the payout ledger

On seed 915, Qwen Flash Next chose **Refresh, Next, and Done** correctly. It returned an empty list for the second page and left two accounts out. The independent row check caught the false completion. DeepSeek V4.1 Flash on four Sparks returned every row on that ledger and on the other 19 paired seeds. That makes it the first candidate for a broader workflow test.

| Deployment | Playwright MCP snapshot · exact / median job | Chrome screenshot · exact / median job |
|---|---:|---:|
| DeepSeek V4.1 Flash 1214 · four GB10s | 5/5 · 2.82 s | 5/5 · 3.57 s |
| Qwen3.8 Flash Next FP4 · one GB10 | 4/5 · 4.25 s | Untested |
| Qwen3.8 Turbo Q6 · one GB10 | 4/5 · 16.45 s | 2/5 · 7.99 s |
| Muse Glimmer 1.5 30B Q4 · one GB10 | 0/5 · 13.70 s | 0/5 · 14.65 s |

All deployments used seeds 911–915. Job medians include early failures. Turbo copied stale rows during refresh. Including time spent on failures, it took 18.21 s per verified MCP result and 30.15 s per verified screenshot result. Glimmer failed first-decision JSON parsing in all ten attempts under the stock 180-token cap. Its ledger-reading accuracy remains unknown.

| DeepSeek on seeds 911–930 | Exact ledgers | Correct actions | Job median / p95 | Median decision | Reported tokens |
|---|---:|---:|---:|---:|---:|
| Playwright MCP snapshot | 20/20 | 60/60 | 2.88 / 3.15 s | 595 ms | 28,018 |
| Chrome screenshot | 20/20 | 60/60 | 3.37 / 3.82 s | 793 ms | 27,332 |

MCP saved **0.49 s per job at the median** on this four-Spark deployment. The first five seeds are included in the 20. The controller waited for each page and removed overlapping rows, and the model received explicit action instructions. Model comparisons include differences in hardware, runtime, and quantization.

The contributor supplied 100 model trials and two scripted controls. We independently regraded all 102 against the seed-generated ledger and reproduced every recorded outcome. Run `python3 check_replication.py` to repeat the audit and recount the 20 DeepSeek pairs. The paired comparison uses batches `paired` and `paired15`; 35 additional DeepSeek repeats are included in the file. [Raw replication records](evidence/BrowseKit-results.jsonl) · [Audit script](check_replication.py)

For the next comparison, use the expanded kit above on identical fresh seeds and report unaided completions, controller corrections, false completions, and total seconds per verified result. [Payout harness used for the replication](https://github.com/joetroyer/browsekit-reviewer/blob/5ad0a588484b7b886b7e14fadc840b520696e460/bench.py)

To repeat this test from a fresh checkout, install Chrome, Python 3.12 and Node 20+ with npm. Start your local OpenAI-compatible server. In the checkout directory run:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci --ignore-scripts
```

Set the port and model ID below to those of your own server. The example uses the Qwen deployment. Use only `mcp` for a text-only deployment. Start with one pair to check the setup, then use `--pairs 5` and a new output filename for the five-pair comparison. Warm-up goes to stderr and each scored attempt goes to the JSONL file. [Contributor’s local adapter](run_local.py)

```sh
PORT=18888
MODEL=Qwen3.8-Flash-Next
.venv/bin/python run_local.py --port "$PORT" --model "$MODEL" mcp screen --seed 911 --pairs 1 > paired.jsonl && .venv/bin/python report.py paired.jsonl
```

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

## What did Qwen score without each change?

| Use case | Baseline | With the change | How to interpret the comparison |
|---|---|---|---|
| Seven known browser workflows | Qwen without completion checks: **90/140 (64.3%)** | Qwen with completion checks: **140/140 (100%)**, median **1.427 s/job** | Same workflow families, different seeds. On the guarded run, 93 jobs finished unaided and 47 needed a correction. |
| Public-site navigation | Qwen alone: **33/50**, median **3.44 s/job** | Jev + Qwen: **34/50**, median **2.81 s/job** | Same 50 assignments. The hybrid gained three and lost two. Total seconds per verified pass, including failures, fell from **6.26 to 5.06**. |
| Desktop browser interaction | Native DeskDive + Qwen: **7/14**, median **13.1 s/job** | DeskDive + Qwen choosing from observed browser controls: **12/14**, median **3.1 s/job** | Same original and changed fixtures. The adapter changed observation, action selection, and pacing together. |

The 90/140 baseline already gave Qwen a browser controller. Native DeskDive is the closest measured comparison here for how Qwen handled these desktop tasks without our shared-control adapter. A standalone OpenAI Skydive score on the same fixtures is still unknown.

## Where speed came from

On five paired synthetic payout seeds, Qwen used the same action-only prompt with five browser interfaces. Each completed **5/5** jobs. Stagehand’s local browser had the lowest median time (1.26 s), followed by indexed Playwright (1.45 s), Chrome DevTools MCP (2.67 s), screenshot observation (3.68 s), and Playwright MCP (4.29 s). This later experiment moved row extraction into code. The earlier five-ledger test above asked Qwen to transcribe the rows itself.

On 14 synthetic browser tasks with the same Qwen choices and visible controls, direct Playwright verified **13/14 at 2.38 s** median, Vercel agent-browser **13/14 at 2.57 s**, and DeskDive **12/14 at 3.43 s**. In a separate test, Pi and DeepSeek Harness each completed **7/7** known jobs by invoking the same MCP workflow. Their cold medians were 9.74 s and 9.90 s, including setup and delivery of the answer.

On the 50 public navigation assignments, Jev alone was fastest at **2.43 s** median but finished **29/50**, compared with **33/50** for Qwen and **34/50** for the hybrid. For a user waiting for a usable result, total seconds spent divided by verified completions is a practical measure: **5.30 s for Jev, 6.26 s for Qwen, and 5.06 s for the hybrid**, including time spent on failed runs.

## How well does it transfer to unfamiliar websites?

Each frozen reader received a starting URL and a question on 300 fresh public sites. Each set contained 50 direct and 50 linked tasks across ten sectors. A point required a locked answer-key match and an independent masked review of the evidence. Every first attempt counted, including stops. Release required **at least 91/100 on each set**.

| Frozen reader | First set | Second set | Third set | Total |
|---|---:|---:|---:|---:|
| Reader 14 (sets 40–42) | 93 | 94 | 89 | 276/300 |
| Reader 15 (sets 43–45) | 89 | 85 | 84 | 258/300 |

Reader 15 added a fallback for a page that had stopped at an overlay even though the answer remained visible. In development, it recovered three independently supported answers on 22 sites selected for prior overlay stops, including the musician credited on a Paris exhibition. It changed zero outcomes on 30 ordinary controls. Across the 300 fresh release assignments it contributed **zero verified gains, zero verified losses, and zero new unsupported claims**. Removing the fallback from those same recorded routes leaves scores of **89, 85, and 84**. The two reader generations faced different sites, so their 18-answer aggregate difference cannot be attributed to the fallback.

Of the 42 release misses, **28 were linked tasks**, and in nine cases the reader saw a link to the reference page but never reached it. That is where faster clicking alone would have left the user waiting for the wrong result. [Reader 14 score data](reader14-scores.json) · [Reader 15 score data](reader15-scores.json)

## Where Skydive and newer browser agents fit

OpenAI reports that Skydive completed OSWorld 2.1 desktop tasks in roughly two minutes versus eleven minutes with its previous computer-use setup, at similar accuracy. Approximate Labs, a separate open-source project, reports about 112 ms per action step for OpenSkydive and 24/60 on its own live OSWorld holdout. These are publisher measurements on different tasks. Neither has a measured score on our matched workflow suite. [OpenAI Skydive evaluation](https://openai.com/index/meet-skydive/) · [Approximate Labs results](https://github.com/approximatelabs/OpenSkydive#readme)

The Browser Use result above used local Qwen. Browser Use also offers BU 4.0 and BU Ultrafast; it reports a 22-second median for completed Ultrafast customer runs. A useful next comparison would give those agents and the Jev–Qwen hybrid identical browser assignments and time limits, then count verified completions, incorrect finishes, seconds, and cost per verified result. Desktop tasks involving drags and window switching are the strongest place to test Skydive. [Browser Use models](https://docs.browser-use.com/open-source/models) · [Ultrafast timing methodology](https://browser-use.com/posts/bu-ultrafast-is-live)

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

This test requires access to the configured BrowseKit checkout, its Chromium runtime, Tesseract on PATH, and the local Qwen service. The kit includes the launcher. The model and research checkout live on the project host. Run from this repository on that host.

```sh
checkout=/path/to/browser-use-tests
BROWSEKIT_HOSTS=example.org "$checkout/.models/browsekit/bin/python" try_reader15.py \
  "$checkout" https://example.org/ "What is this domain intended for?" --image evidence.png
```

A claim includes the source URL, answer, quote, and context. If a pixel witness was used, the launcher saves it at the specified unused filename. A stop returns its status and reason when available. To test transfer, choose a different public site and set BROWSEKIT_HOSTS to its exact starting hostname. Keep the expected answer outside the prompt. Write down your question and expected source before the run. Give one point only if the answer matches and the returned evidence establishes the right subject and conditions. Count a stop as zero; keep each first attempt. The example.org question is a smoke test. The previously published 300-site evaluation is the stronger reliability measurement.

For the original Reader 14 audit from the configured checkout, run `.models/browsekit/bin/python -B -m real20.tide_verdict fourteenth` from its root. Reader 15's finalized per-set summaries are under `results/real20/tide/fifteenth/set{1,2,3}/summary.json`.
