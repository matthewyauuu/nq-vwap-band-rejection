# H3 result: development

Hypothesis: trades whose signal bar comes when ADX(14) on 5-minute bars is below 20 have a higher mean net R per trade than trades when ADX is 20 or above.
Test: Welch test on per-session means, two-sided, alpha 0.01 (pass if t >= 2.58), 99% interval, minimum effect 0.15R.

## Registered test

| | |
|---|---|
| Trades (low ADX / high ADX) | 7681 / 13676 |
| Sessions (low ADX / high ADX) | 1571 / 1687 |
| Trades without an ADX value (left out) | 0 |
| Mean of per-session means, low ADX | -0.1296 |
| Mean of per-session means, high ADX | -0.0594 |
| Difference (low - high) | -0.0703 |
| Standard error | 0.0131 |
| t | -5.36 |
| 99% interval | -0.1040 to -0.0365 |
| MDE (80% power) | 0.0448 |
| **Verdict** | **Not supported, ruled out** (high-ADX trades do significantly better) |

## Description only (not tested; cannot change the verdict)

Mean net R per trade by ADX band:

| ADX at signal bar | trades | share | mean net R |
|---|---|---|---|
| below 15 | 2957 | 13.8% | -0.1035 |
| 15-20 | 4724 | 22.1% | -0.0759 |
| 20-25 | 4401 | 20.6% | -0.0396 |
| 25-30 | 3262 | 15.3% | -0.0707 |
| 30 and above | 6013 | 28.2% | -0.0467 |

Low vs high ADX for band-1 and band-2 trades separately (means per trade, not per session):

| Band | low-ADX trades | low-ADX mean net R | high-ADX trades | high-ADX mean net R | difference |
|---|---|---|---|---|---|
| 1 | 5150 | -0.0828 | 7094 | -0.0394 | -0.0434 |
| 2 | 2531 | -0.0940 | 6582 | -0.0617 | -0.0323 |
