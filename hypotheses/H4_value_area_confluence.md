# H4: Rejections where the band lines up with the prior session's value area do better
 
**Status:** pre-registered. No result for this hypothesis had been computed when this file was committed.
**Registered:** December 10, 2026
**Author:** Matthew Yau
 
The baseline rule, data, cleaning, costs and limitations are in `H1_baseline_rule.md`. This file only adds what is specific to H4.
 
---

## 1. Question

When the band the signal bar touched sits close to the previous session's value area high (VAH) or value area low (VAL), does the trade earn more?

## 2. Prediction

**Confluent** trades have a **higher** mean net R per trade than other trades.

The test is two-sided, so a significant result in the other direction is reported as such.

## 3. Why

Two separate references at the same price (a VWAP band and the edge of the previous session's value area) should make a stronger rejection zone than either alone.

## 4. Definition

**Value area of a session:**
1. Each 1-minute bar's volume is placed at its typical price, (high + low + close) / 3, in **1-point bins**
2. The point of control (POC) is the bin with the most volume.
3. Starting from the POC, the larger of the two neighbouring bins is added, one at a time, until **70% of the session's volume** is inside. If the two neighbours are equal, the upper one is added first.
4. VAH is the top of the highest bin inside; VAL is the bottom of the lowest.

This approximates a volume profile from 1-minute bars. Real volume-at-price data would differ.

**Prior session:** the previous **kept** session. If a session was dropped by the cleaning rule, the one before it is used.

**Confluent:** a trade is confluent if
 
> |band level − nearest of prior VAH and VAL| ≤ 0.2 x 1R
 
with each part taken at a fixed time:
 
| Part | Taken at |
|---|---|
| Band level | the band the signal bar touched, as of the **bar before the signal bar** (VWAP ± kσ, the same level the rule used to find the signal) |
| Prior VAH and VAL | the previous kept session, fixed for the whole session |
| 1R | the **close of the entry bar** (the confirmation bar): \|entry − stop\| |
 
So confluence is **decided at the close of the entry bar**, the moment the trade is entered. Everything it uses is known by then, and nothing after entry is used.

**Why the band level comes from the bar before the signal bar.** H4 asks whether the price the market just rejected was also near the prior session's VAH or VAL. The signal bar's high (for a short) or low (for a long) touched the band **as of the bar before it**, so that is the rejected level. The band at the signal bar's own close already includes the signal bar, so it has usually moved slightly outward, to a price the bar may never have reached. Using it would test confluence at a level nobody traded at.

**Trades left out of H4:**
- Trades in the first session of the data (no prior session).
- Trades in the **Monday, Tuesday and Wednesday sessions of roll week** (the week of the third Friday of March, June, September and December). The data switches contracts on the roll-week Monday, so the prior session's value area is on the old contract's prices. Tuesday and Wednesday are a buffer in case the switch day differs in some years.

Code: 'src/features.py', functions 'value_area', 'prior_value_areas' and 'roll_exclusion_sessions'

## 5. Test

| Item | Value |
|---|---|
| Per session | mean net R per trade of the session's confluent trades, and of its other trades. A session can be in both groups. |
| Statistic | (mean of confluent session means) − (mean of other session means) |
| Standard error | Welch: √(var_conf / n_conf + var_other / n_other), over session means |
| Significance | two-sided, α = 0.01, pass if **t ≥ 2.58** |
| Interval | 99%: difference ± 2.576 × SE |

## 6. Verdict

The same table as H1, applied to the difference (confluent - other):

| Verdict | Condition |
|---|---|
| **Supported and worth trading** | t ≥ 2.58 and the whole 99% interval is at or above 0.15R |
| **Supported, below the minimum effect** | t ≥ 2.58 but the 99% interval reaches below 0.15R |
| **Not supported, ruled out** | t < 2.58 and the whole 99% interval is below 0.15R |
| **Not supported, inconclusive** | t < 2.58 and the 99% interval reaches 0.15R or above |

A t ≤ −2.58 falls under "ruled out" and is reported as confluent trades doing significantly worse.

## 7. Power

From 'results/power_check.txt' (0.2R zone): 1,411 confluent trades in 817 sessions, 18,965 other trades in 1,610 sessions, 981 trades left out. SE 0.0237R, **MDE 0.081R**. Expected holdout MDE: about 0.124R.

## 8. Change made before registration

The confluence zone was first set at **0.1R**. The power check at 0.1R gave 691 confluent trades and a development MDE of 0.105R, which scaled to about 0.161R in the holdout. The zone was widened to **0.2R** for power reasons only. No performance figure had been computed at either width. Both power check outputs are in the commit history.

## 9. Holdout

H4 goes to the holdout if its development verdict is either:
- **Supported and worth trading**, or
- **Supported, below the minimum effect**.

It does not go if the verdict is "not supported" (ruled out or inconclusive).

The holdout is run once, together with every other hypothesis that goes, using the same
definitions, test and verdict table. H4 is confirmed only if the holdout t is **+2.58 or higher**. The holdout verdict is reported whatever it is.

## 10. Reported as description

- Confluence with VAH and with VAL separately
- Confluent trades where level sits on the side of the trade expects to reject (VAH for shorts, VAL for longs) vs the opposite side
- The comparison for band-1 and band-2 trades separately
