# BrowseKit benchmark results

The last fully graded public-site evaluation at this report snapshot scored **93/100, 94/100, and 89/100**. The target is 91 on each of three independently enrolled sets. The third set missed by two answers. Reproduce these totals with `python3 check_scores.py`.

| Test | Result |
|---|---|
| Hosted TypeSafe Jev vs. local Qwen on seven synthetic workflows | Jev completed 116/140, Qwen 90/140. Median decision latency was 127 ms and 153 ms respectively. Both missed all 20 coupon comparisons. The recorded hosted comparison was with Jev. An Astra comparison is unverified. |
| Qwen with completion checks | 140/140 verified, including 93 without correction and 47 where the controller corrected a choice. |
| Same Qwen through five browser interfaces | Each passed five of five matched synthetic payout jobs. Median task times were 1.26 s for Stagehand local, 1.45 s for indexed Playwright, 2.67 s for Chrome DevTools MCP, 3.68 s for screenshots, and 4.29 s for Playwright MCP. |
| Complete upstream agents with local Qwen | Browser Use scored 4/14 with a 40.56 s median. Stagehand scored 3/14 with a 21.98 s median. Each received up to nine requests per synthetic task. |
| One MCP workflow in two shells | Pi and DeepSeek Harness both returned the correct answer on 7/7 known jobs using Qwen. Median cold end-to-end times were 9.74 s and 9.90 s. |

## Scoring and release status

Each public-site set contains 50 direct and 50 linked tasks across ten sectors. The reader receives a start URL and a question. A point requires a key match and independent masked support for the exact claim. The denominator includes all first attempts, including stops. The synthetic workflow tests additionally verify effects such as a downloaded file or a restored setting.

Reader 15 gained three verified answers on 22 development sites selected for earlier overlay stops. It read only visible screenshot evidence and corroborated the answer with OCR. The gains were the musician Acid Arab, a ten-seat hamburger stand, and an extra Wednesday opening on 6 January. The 30 ordinary controls showed zero change. Across all 52 development comparisons there were zero losses, new unsupported claims, or new stops.

As of the December 27, 2026 evening run, Reader 15 qualified for fresh blind sets 43–45. Its verified release scores were pending. The included 300-row export covers Reader 14. [Run the tests](README.md).
