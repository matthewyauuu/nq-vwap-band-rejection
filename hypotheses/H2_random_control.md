# H2: The rule's signal beats a random entry in the same zone

**Status:** pre-registered. No result for this hypothesis had been computed when this file was committed.
**Registered:** December 9, 2026
**Author:** Matthew Yau

The baseline rule, data, cleaning, costs and limitations are in 'H1_baseline_rule.md'. This file only adds what is specific to H2.

---

## 1. Question

H1 ask whether the rule makes money. H2 asks **why**: is it the touch, rejection and confirmation that matter, or would any fade toward VWAP from the same distance do just as well?

## 2. Prediction

Per session, the rule's mean net R per trade is **higher** than the mean net R per trade of a random-entry control.

The test is two-sided, so a significant result in the other direction (the control beats the rule) is reported as such.

## 3. Why

If the bands work as rejection zones, the signal should pick better entries than chance. If it doesn't, any H1 profit comes from fading toward VWAP in general, and the signal adds nothing.

## 4. The control

In each session:

1. Up to **20 one-minute bars** are drawn at random, without repeats, from the bars inside the entry window (19:00 to 15:00, the same as the rule). The random seed is the session date as a number (example 20190305), so the control can be repeated exactly.
2. At each drawn bar, the distance of its close from VWAP decides the trade, using that bar's VWAP and σ:

| Close's distance from VWAP | Trade |
|---|---|
| 0 to 1σ | fade toward VWAP, band-1 stop (2σ level) |
| more than 1σ to 2σ | fade toward VWAP, band-2 stop (3σ level), break-even rule applies |
| more than 2σ, or exactly at VWAP | no trade |

3. Entry is at that bar's close. Exits, target, break-even, gaps and the 2-tick cost are **exactly as in the rule**

The control has no touch, rejection or confirmation condition, and its trades may overlap each other (the one-position rule doesn't apply). Each draw is an independent sample of "a fade from this distance at a random time".

Code: 'src/rule.py', function 'random_control'.

## 5. Test

| Item | Value |
|---|---|
| Per session | d = (rule's mean net R per trade) − (control's mean net R per trade) |
| Sessions used | sessions with at least one rule trade and one control trade |
| Statistic | mean of d over sessions; each session counts once |
| Standard error | SD of d / √(number of sessions) (paired test) |
| Significance | two-sided, α = 0.01, pass if **t ≥ 2.58** |
| Interval | 99%: mean ± 2.576 × SE |

Since each session counts once, this mean weights sessions equally, not trades. It is not the same number as H1's mean (average per trade).

## 6. Verdict

The same table as H1, applied to the difference:

| Verdict | Condition |
|---|---|
| **Supported and worth trading** | t ≥ 2.58 and the whole 99% interval is at or above 0.15R |
| **Supported, below the minimum effect** | t ≥ 2.58 but the 99% interval reaches below 0.15R |
| **Not supported, ruled out** | t < 2.58 and the whole 99% interval is below 0.15R |
| **Not supported, inconclusive** | t < 2.58 and the 99% interval reaches 0.15R or above |

A t ≤ −2.58 falls under "ruled out" and is reported as the control significantly beating the rule.

## 7. Power
 
From `results/power_check.txt`: 1,687 paired sessions, 31,374 control trades (fewer than 20 × 1,687 because draws more than 2σ from VWAP give no trade). SE 0.0052R, **MDE 0.018R**. Expected holdout MDE: about 0.027R.
 
## 8. Holdout

H2 goes to the holdout if its development verdict is either:
- **Supported and worth trading**, or
- **Supported, below the minimum effect**.

It does not go if the verdict is "not supported" (ruled out or inconclusive).

The holdout is run once, together with every other hypothesis that goes, using the same
control (each session's random draws seeded by its own date in the same way), test and verdict table. H2 is confirmed only if the holdout t is **+2.58 or higher**. The holdout verdict (from the same four-row table) is reported whatever it is.

## 9. Reported as description

- The comparison for band-1 and band-2 trades separately (rule band-1 vs control 0-1σ, rule band-2 vs control 1-2σ)
- Number of control trades per session
- Entry distance from VWAP, |close − VWAP| / σ at entry, for both rule and control trades:
  share of trades in bins of 0.25σ from 0 to 2σ
- Distance matched comparison: bins are matched on band type and 0.25σ distance. In each bin where both groups have at least 30 trades, the mean net R per trade for rule and control will be computed and compared.
