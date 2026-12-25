# H2 result: development

Hypothesis: per session, the rule's mean net R per trade is higher than a random-entry control's.
Test: paired by session, two-sided, alpha 0.01 (pass if t >= 2.58), 99% interval, minimum effect 0.15R.

## Registered test

| | |
|---|---|
| Sessions (with both rule and control trades) | 1687 |
| Rule trades / control trades | 21357 / 31374 |
| Mean of per-session rule means | -0.0832 |
| Mean of per-session control means | -0.0466 |
| Mean difference (rule - control) | -0.0365 |
| Standard error | +0.0052 |
| t | -7.06 |
| 99% interval | -0.0499 to -0.0232 |
| MDE (80% power) | 0.0177 |
| Verdict | Not supported, ruled out (the control significantly beats the rule) |

## Description only (cannot change the verdict)

By band (control band set by distance: 0-1 sigma is band-1, 1-2 sigma is band-2). Means here are per trade, not per session:

| Band | rule trades | rule mean net R | control trades | control mean net R | difference |
|---|---|---|---|---|---|
| 1 | 12244 | -0.0576 | 17240 | -0.0464 | -0.0112 |
| 2 | 9113 | -0.0707 | 14134 | -0.0463 | -0.0244 |

Control trades per session: median 19, min 13, max 20

Entry distance from VWAP, |entry - VWAP| / sigma at the entry bar (share of each group's trades in that band):

| Band | Distance (sigma) | rule share | control share |
|---|---|---|---|
| 1 | 0.00-0.25 | 4.9% | 22.8% |
| 1 | 0.25-0.50 | 12.3% | 24.6% |
| 1 | 0.50-0.75 | 32.5% | 25.9% |
| 1 | 0.75-1.00 | 49.6% | 26.7% |
| 1 | 1.00-1.25 | 0.7% | 0.0% |
| 1 | 1.25-1.50 | 0.0% | 0.0% |
| 2 | 0.00-0.25 | 0.3% | 0.0% |
| 2 | 0.25-0.50 | 0.5% | 0.0% |
| 2 | 0.50-0.75 | 1.3% | 0.0% |
| 2 | 0.75-1.00 | 2.5% | 0.0% |
| 2 | 1.00-1.25 | 6.0% | 32.4% |
| 2 | 1.25-1.50 | 15.5% | 29.6% |
| 2 | 1.50-1.75 | 37.5% | 23.3% |
| 2 | 1.75-2.00 | 36.1% | 14.8% |
| 2 | over 2.00 | 0.2% | 0.0% |

Distance-matched comparison (bins matched on band and 0.25 sigma distance; only bins with at least 30 trades in both groups):

| Band | Distance (sigma) | rule trades | rule mean net R | control trades | control mean net R | difference |
|---|---|---|---|---|---|---|
| 1 | 0.00-0.25 | 602 | -0.0632 | 3926 | -0.0377 | -0.0254 |
| 1 | 0.25-0.50 | 1506 | -0.0670 | 4249 | -0.0328 | -0.0342 |
| 1 | 0.50-0.75 | 3974 | -0.0595 | 4466 | -0.0490 | -0.0106 |
| 1 | 0.75-1.00 | 6069 | -0.0514 | 4599 | -0.0638 | +0.0124 |
| 2 | 1.00-1.25 | 545 | -0.0851 | 4573 | -0.0330 | -0.0520 |
| 2 | 1.25-1.50 | 1417 | -0.0882 | 4182 | -0.0516 | -0.0366 |
| 2 | 1.50-1.75 | 3413 | -0.0794 | 3290 | -0.0566 | -0.0228 |
| 2 | 1.75-2.00 | 3292 | -0.0524 | 2089 | -0.0484 | -0.0040 |

Rule trades in a compared bin: 20818 of 21357 (97.5%)
