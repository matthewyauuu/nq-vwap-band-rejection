# H4 result: development

Hypothesis: trades whose touched band is within 0.2R of the prior session's VAH or VAL have a higher mean net R per trade than other trades.
Test: Welch test on per-session means, two-sided, alpha 0.01 (pass if t >= 2.58), 99% interval, minimum effect 0.15R.

## Registered test

| | |
|---|---|
| Trades (confluent / other) | 1411 / 18965 |
| Sessions (confluent / other) | 817 / 1610 |
| Trades left out: no prior session | 8 |
| Trades left out: roll-week Mon-Wed sessions | 973 |
| Mean of per-session means, confluent | -0.1032 |
| Mean of per-session means, other | -0.0852 |
| Difference (confluent - other) | -0.0180 |
| Standard error | 0.0237 |
| t | -0.76 |
| 99% interval | -0.0790 to +0.0430 |
| MDE (80% power) | 0.0810 |
| **Verdict** | **Not supported, ruled out** |

## Description only (not tested; cannot change the verdict)

Means here are per trade, not per session.

Confluent trades by nearest level:

| Nearest level | trades | mean net R |
|---|---|---|
| VAH | 740 | -0.0460 |
| VAL | 671 | -0.0761 |

Confluent trades by side of the level (expected: VAH for shorts, VAL for longs):

| Side of the level | trades | mean net R |
|---|---|---|
| Expected | 919 | -0.0699 |
| Opposite | 492 | -0.0425 |

Confluent vs other for band-1 and band-2 trades separately:

| Band | confluent trades | confluent mean net R | other trades | other mean net R | difference |
|---|---|---|---|---|---|
| 1 | 838 | -0.0559 | 10813 | -0.0598 | +0.0039 |
| 2 | 573 | -0.0668 | 8152 | -0.0713 | +0.0045 |
