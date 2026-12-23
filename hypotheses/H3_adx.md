# H3: The rule does better when ADX is low

**Status:** pre-registered. No result for this hypothesis had been compute when this file was committed.
**Registered:** December 9, 2026
**Author:** Matthew Yau

The baseline rule, data, cleaning, costs and limitations are in 'H1_baseline_rule.md'. This file only adds what is specific to H3.

---

## 1. Question

Does the rule earn more when the market isn't trending?

## 2. Prediction

Trades whose signal bar comes when **ADX(14) on 5-minute bars is below 20** have a **higher** mean net R per trade than trades when ADX is 20 or above.

The test is two-sided, so a significant result in the other direction is reported as such.

## 3. Why

The rule fades moves back to VWAP. In a strong trend, price is more likely to push through tha bands than return to VWAP (strong trend also tend to push VWAP in the direction of trend). ADX measures trend strength without direction, and readings below 20 are the conventional sign of a market with no clear trend (Wilder, 1978).

## 4. Definition

- **ADX:** Wilder's ADX with period 14, on 5-minute bars built from the 1-minute bars (open = first, high = max, low = min, close = last).
- **One continuous series** across sessions. Unlike VWAP, ADX does not reset at 18:00. The first 5-minute bar of each session includes the gap from the previous close in its true range.
- **Smoothing:** exponential with α = 1/14 (Wilder's method), started from the first value. The first 28 five-minute bars of the loaded data get no ADX (warm-up).
- **Timing:** the ADX of the last 5-minute bar **complete by the signal bar's close**. A 5-minute bar is complete at the end of its fifth minute.
- **Groups:** low ADX = ADX < 20 at the signal bar; high ADX = ADX ≥ 20. Trades without an ADX value (warm-up only) are left out.

Code: `src/features.py`, functions `adx_5min` and `adx_at`.

## 5. Test

The same table as H1, applied to the difference (low ADX − high ADX):
 
| Verdict | Condition |
|---|---|
| **Supported and worth trading** | t ≥ 2.58 and the whole 99% interval is at or above 0.15R |
| **Supported, below the minimum effect** | t ≥ 2.58 but the 99% interval reaches below 0.15R |
| **Not supported, ruled out** | t < 2.58 and the whole 99% interval is below 0.15R |
| **Not supported, inconclusive** | t < 2.58 and the 99% interval reaches 0.15R or above |

A t ≤ −2.58 falls under "ruled out" and is reported as high-ADX trades doing significantly better.

## 7. Power
 
From `results/power_check.txt`: 7,681 low-ADX trades in 1,571 sessions, 13,676 high-ADX trades in 1,687 sessions. No trade lacked an ADX value. SE 0.0131R, **MDE 0.045R**. Expected holdout MDE: about 0.068R.

## 8. Holdout

H3 goes to the holdout if its development verdict is either:
- **Supported and worth trading**, or
- **Supported, below the minimum effect**.

It does not go if the verdict is "not supported" (ruled out or inconclusive).

The holdout is run once, together with every other hypothesis that goes, using the same
definitions, test and verdict table. H3 is confirmed only if the holdout t is **+2.58 or higher**. The holdout verdict is reported whatever it is.

## 9. Reported as description

- Mean net R by ADX band (below 15, 15-20, 20-25, 25-30, 30 and above)
- The comparison for band-1 and band-2 trades separately

## 10. Limitation

- The threshold of 20 is a convention, not fitted to this data. A different threshold could give a different answer, and other thresholds are not tested.
- ADX includes price jump at rolls.
