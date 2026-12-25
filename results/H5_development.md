# H5 result: development

Hypothesis: trades entered around the major session opens have a different mean net R per trade than trades entered at other times (no direction predicted).
Test: Welch test on per-session means, two-sided, alpha 0.01 (pass if |t| >= 2.58), 99% interval, minimum effect 0.15R in either direction.

## Registered test

| | |
|---|---|
| Trades (in window / other times) | 9820 / 11537 |
| Sessions (in window / other times) | 1686 / 1686 |
| Mean of per-session means, in window | -0.0762 |
| Mean of per-session means, other times | -0.0769 |
| Difference (in window - other times) | +0.0007 |
| Standard error | 0.0113 |
| t | +0.06 |
| 99% interval | -0.0285 to +0.0299 |
| MDE (80% power) | 0.0387 |
| **Verdict** | **Not supported, ruled out** |

## Description only (not tested; cannot change the verdict)

Each window separately (means per trade, not per session):

| Entry time | trades | share | mean net R | minus other times |
|---|---|---|---|---|
| Asia open | 4138 | 19.4% | -0.0996 | -0.0385 |
| London open | 2273 | 10.6% | -0.0483 | +0.0128 |
| New York AM | 3409 | 16.0% | -0.0363 | +0.0247 |
| Other times | 11537 | 54.0% | -0.0610 | - |

A difference here is between times of day. It could come from volatility or, for the Asia window, from tight bands soon after the 18:00 reset, not from the opens themselves.
