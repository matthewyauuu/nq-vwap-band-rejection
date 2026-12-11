# H5: The rule does differently around the major session opens
 
**Status:** pre-registered. No result for this hypothesis had been computed when this file was committed.
**Registered:** December 10, 2026
**Author:** Matthew Yau
 
The baseline rule, data, cleaning, costs and limitations are in `H1_baseline_rule.md`. This file only adds what is specific to H5.
 
---

## 1. Question

Does the rule earn a different amount when trades are entered around the opens of the Asian, London and New York sessions than at other times?

## 2. Prediction

**No direction is predicted.** Around a major open, new participants arrive, which could make band rejections more reliable (more two-sided trading, making it more mean-reversive) or less reliable (stronger directional moves through bands). H5 tests whether there is a difference either way.

## 3. Definition

A trade is **in a window** if its **entry bar** falls inside any of these sessions, each defined in its own local time:

| Window | Local time | New York time |
|---|---|---|
| Asia open | 09:00–11:00 Tokyo | 19:00–21:00 (US winter) or 20:00–22:00 (US summer) |
| London open | 08:00–10:00 London | usually 03:00–05:00; 04:00–06:00 in the weeks when only one of the US and UK is on daylight saving |
| New York AM | 09:30–11:00 New York | 09:30–11:00 |

Each window includes its start and excludes its end. Timestamps are converted to each city's time zone, so daylight-saving changes are handled automatically. All other entries in the 19:00-15:00 window are **other times**.

Code: 'src/features.py', function 'in_session_window'.

## 4. Test

| Item | Value |
|---|---|
| Per session | mean net R per trade of the session's in-window trades, and of its other trades. A session can be in both groups. |
| Statistic | (mean of in-window session means) − (mean of other session means) |
| Standard error | Welch: √(var_in / n_in + var_other / n_other), over session means |
| Significance | two-sided, α = 0.01, pass if **\|t\| ≥ 2.58** in either direction |
| Interval | 99%: difference ± 2.576 × SE |

## 5. Verdict

With no predicted direction, "worth trading" means a difference of at least 0.15R **either way**:

| Verdict | Condition |
|---|---|
| **Supported and worth trading** | \|t\| ≥ 2.58 and the whole 99% interval is at or above +0.15R, or at or below −0.15R |
| **Supported, below the minimum effect** | \|t\| ≥ 2.58 but the 99% interval reaches inside −0.15R to +0.15R |
| **Not supported, ruled out** | \|t\| < 2.58 and the whole 99% interval is inside −0.15R to +0.15R |
| **Not supported, inconclusive** | \|t\| < 2.58 and the 99% interval reaches +0.15R or −0.15R or beyond |

The result is reported with its direction: "windows better" or "windows worse".

## 6. Power

From `results/power_check.txt`: 9,820 in-window trades and 11,537 other trades, each group in 1,686 sessions. SE 0.0113R, **MDE 0.039R**. Expected holdout MDE: about 0.059R.

## 7. Holdout

H5 goes to the holdout if its development verdict is either:
- **Supported and worth trading**, or
- **Supported, below the minimum effect**.

It does not go if the verdict is "not supported" (ruled out or inconclusive).

The holdout is run once, together with every other hypothesis that goes, using the same
definitions, test and verdict table. H5 is confirmed only if the holdout t is **+2.58 or higher with same sign as in development**. 

A significant holdout result in the opposite direction is reported as a reversal, not a confirmation.

## 8. Reported as description

- Each window separately (Asia, London, New York AM) against other times
- Number of trades per window

## 9. What a result would and wouldn't show

H5 compares times of day, so a difference can't be pinned on the opens themselves:
 
- **Volatility:** the session opens are usually busier and more volatile than the hours around them.
- **Session reset:** the Asia window covers the first hours after VWAP and σ reset at 18:00, when σ is small and bands are tight. Hours 19:00 and 20:00 have the most entries of any hour (2,174 and 2,147 in development). An Asia-window result could reflect "early session, narrow bands" rather than "Asia open".
 
The result is described as "major session opens vs other times", not as a test of trading volume or of what causes any difference.
