# H1 result: development

Hypothesis: the baseline rule's mean net R per trade is greater than zero.
Test: session-clustered mean, two-sided, alpha 0.01 (pass if t >= 2.58), 99% interval, minimum effect 0.15R.

## Registered test

| | |
|---|---|
| Sessions | 1687 |
| Trades | 21357 |
| Mean net R per trade | -0.0632 |
| Standard error | 0.0051 |
| t | -12.50 |
| 99% interval | -0.0762 to -0.0502 |
| MDE (80% power) | 0.0173 |
| **Verdict** | **Not supported, ruled out** (significant in the opposite direction) |

## Description only (not tested; cannot change verdict)

Mean gross R per trade (before the 2-tick cost): -0.0158

| Band| trades | share | mean net R |
|---|---|---|---|
| 1 | 12244 | 57.3% | -0.0576 |
| 2 | 9113 | 42.7% | -0.0707 |

| Side| trades | share | mean net R |
|---|---|---|---|
| long | 10528 | 49.3% | -0.0505 |
| short | 10829 | 50.7% | -0.0756 |

| Exit reason| trades | share | mean net R |
|---|---|---|---|
| forced | 231 | 1.1% | -0.0980 |
| stop | 11119 | 52.1% | -0.6288 |
| target | 10007 | 46.9% | +0.5661 |

Band-2 trades whose stop moved to break-even: 72.9% of 9113

No-stop version (same entries; exit only at VWAP or the session's last bar; same 1R and cost):

| | trades | mean net R |
|---|---|---|
| All | 21357 | -0.1208 |
| Band-1 | 12244 | -0.1059 |
| Band-2 | 9113 | -0.1409 |

| Entry hour (New York)| trades | share | mean net R |
|---|---|---|---|
| 19 | 2174 | 10.2% | -0.1159 |
| 20 | 2147 | 10.1% | -0.0988 |
| 21 | 1577 | 7.4% | -0.0811 |
| 22 | 962 | 4.5% | -0.0490 |
| 23 | 618 | 2.9% | -0.0905 |
| 0 | 476 | 2.2% | -0.0887 |
| 1 | 687 | 3.2% | -0.0602 |
| 2 | 897 | 4.2% | -0.0637 |
| 3 | 1331 | 6.2% | -0.0524 |
| 4 | 928 | 4.3% | -0.0522 |
| 5 | 645 | 3.0% | -0.0108 |
| 6 | 576 | 2.7% | -0.0470 |
| 7 | 666 | 3.1% | -0.0735 |
| 8 | 951 | 4.5% | -0.0699 |
| 9 | 1973 | 9.2% | -0.0325 |
| 10 | 1822 | 8.5% | -0.0396 |
| 11 | 1042 | 4.9% | -0.0155 |
| 12 | 705 | 3.3% | -0.0284 |
| 13 | 578 | 2.7% | -0.0405 |
| 14 | 594 | 2.8% | -0.0876 |
| 15 | 8 | 0.0% | +0.2138 |

| Session year| trades | share | mean net R |
|---|---|---|---|
| 2016 | 49 | 0.2% | -0.0966 |
| 2017 | 2248 | 10.5% | -0.1303 |
| 2018 | 3073 | 14.4% | -0.0677 |
| 2019 | 2908 | 13.6% | -0.0882 |
| 2020 | 3038 | 14.2% | -0.0622 |
| 2021 | 3305 | 15.5% | -0.0479 |
| 2022 | 3505 | 16.4% | -0.0351 |
| 2023 | 3231 | 15.1% | -0.0363 |
