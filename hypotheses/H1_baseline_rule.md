# H1: The baseline VWAP band rejection rule earns more than zero net R per trade

**Status:** pre-registered. No result for this hypothesis had been computed when this file was committed.
**Registered:** December 8, 2026
**Author:** Matthew Yau

---

## 1. Question

When NQ rejects off a session VWAP deviation band and the next bar confirms, does fading the move back to VWAP make money after costs?

## 2. Prediction

The mean net R per trade of the baseline rule is **greater than zero**.

The test is two-sided, so a significant negative result is reported as such.

## 3. Why the rule might work

The VWAP deviation bands work as **rejection zones**. When price reaches a band from the VWAP side and closes back inside it, participants have refused prices that far from the session's volume-weighted average. A confirmation bar in the direction of VWAP shows that the refusal has followed through. The rule then trades back to VWAP.

This only covers rejections **toward** VWAP. A band touched from below rejects downward, and a band touched from above rejects upward. That is why a band-2 short moves its stop to break-even once price falls to the 1-sigma band from above: the 1-sigma band is now expected to act as support for the trade.

Retail traders widely use VWAP bands, but no published test of this exact rule was found.

## 4. Data

| Item | Value |
|---|---|
| Instrument | NQ (E-mini Nasdaq-100 futures), continuous series |
| Bars | 1-minute OHLCV, file 'data/NASDAQ100_futures_1m_2016-11-27_2026-11-27.csv', timestamps in UTC converted to New York Time |
| Session | 18:00 to 16:59 New York time |
| Development | sessions 2016-11-28 to 2023-11-26: 1,807 sessions, 1,687 kept |
| Holdout | sessions 2023-11-27 to 2026-11-24. not loaded until the holdout run. |
| Cleaning | keep a session if it has at least 1,300 bars and its last bar is at or after 16:00 |

**Contract rolls.** The data switches contracts at the 18:00 open of the roll week Monday session (jumps of about +1.0 to 1.2% in 2022 and 2023). VWAP and sigma reset at 18:00, so every session's prices come from one contract and H1 needs no roll adjustment.

## 5. The rule

All levels use **session VWAP and σ**, calculated from 18:00. This is not the regular-hours (09:30) VWAP many traders use.

**Bands.** Typical price = (high + low + close) / 3. VWAP and σ are volume-weighted over the session so far. Bands are VWAP ± kσ for k = 1, 2, 3. Signals compare a bar with the **previous bar's** bands.

**Signal bar** (short; the long side is the mirror image):
1. The bar opens below the band.
2. Its high reaches the band (touching counts).
3. It closes back below the band.
4. Its high stays below the next band.

If the band reached is 1σ, it's a **band-1 trade**. If it's 2σ, it's a **band-2 trade**. A bar reaching 3σ gives no signal.

**Confirmation bar.** The next bar must be bearish (close < open) and close above VWAP. Otherwise, the setup is cancelled, and a new signal bar is needed.

**Entry.** At the confirmation bar's close, if that bar is between 19:00 and 15:00 (bars labelled by their start time).

**Stop.** Fixed at entry: the 2σ level for band-1 trades, the 3σ level for band-2 trades, using the bands at the confirmation bar's close.

**Break-even (band-2 only).** At the close of a bar that touches the live 1σ band before VWAP is reached, the stop moves to the entry price from the next bar on. This happens at most once.

**Target.** The live VWAP, taken from the previous bar.

**Exits.**
- A trade still open at the session's last bar closes at that bar's close.
- If a bar opens beyond the stop, the exit is at the open.
- If one bar reaches both the stop and the target, the stop counts.
- If a bar opens beyond the target, the exit is at the open.

**Positions.** One position at a time.

**Rules set in code**
1. A bar that touches an upper and lower band at the same time gives no signal.
2. No signal is possible while σ is zero or missing (start of session).
3. A setup is skipped if the entry is at or beyond the stop level.
4. After an exit, the next signal bar can be no earlier than the bar after the exit bar.
5. If a bar reaches the stop and the 1σ band, the stop counts first and break-even never applies.

Code: 'src/rule.py'.
Self-test: 'scripts/rule_selftest.py'

## 6. Measurement

- **1R** = the distance from entry to original stop. Break-even doesn't change it.
- **Cost** = 2 ticks (0.50 points) per round trip, on every trade, including gaps and forced exits.
- **Net R** = side x (exit - entry) / 1R - cost / 1R

**Minimum effect worth trading:** 0.15R net per trade.

## 7. Test

| Item | Value |
|---|---|
| Statistic | mean net R per trade over all development trades (band-1 and band-2 together) |
| Standard error | clustered by session (`clustered_mean_test` in `src/stats.py`). Trades on the same day are not treated as independent. |
| Significance | two-sided, α = 0.01 (0.05 / 5 hypotheses, Bonferroni). Pass if **t ≥ 2.58** |
| Interval | 99% interval: mean ± 2.576 × SE |

## 8. Verdict
| Verdict | Condition                                                |
|---|----------------------------------------------------------|
| **Supported and worth trading** | t ≥ 2.58 and the whole 99% interval is at or above 0.15R |
| **Supported, below the minimum effect** | t ≥ 2.58 but the 99% interval contains 0.15R |
| **Not supported, ruled out** | t < 2.58 and the whole 99% interval is below 0.15R |
| **Not supported, inconclusive** | t < 2.58 and the 99% interval contains 0.15R |

## 9. Power
From 'results/power_check.txt' (development data, before any performance figure was computed):

- 21,357 trades in 1,687 sessions (median 12 per session)
- SE 0.0051R, **MDE 0.017R** at 80% power, well below 0.15R
- Expected holdout MDE: about 0.026R, scaling the SE by √(1,687 / ~723 sessions)

## 10. Holdout

If H1 is **supported** (either of the first two verdicts), it goes to the holdout together with every other supported hypothesis, in one run. H1 is confirmed only if the holdout t is +2.58 or higher (a positive mean, as predicted). A t of −2.58 or lower is reported as a significant loss. The holdout is run once and never re-run.

## 11. Reported as description only (not tested)

None of these can change H1's verdict:

- Band-1 and band-2 trades separately
- Long and short trades separately
- The no-stop version: the same entries, exiting only at VWAP or session's last bar, to show whether direction is right regardless of stop
- Exit reasons (stop, target, forced), how often break-even was used
- Number of trades and mean net R by hour and by year

## 12. Disclosures
- 
- I ran an earlier pre-registered ORB study on the same data, including its holdout. From it I know the holdout period was more volatile than development, 2024 was strong for the ORB rule, and Thursdays and Fridays did well. None of this was used to design this rule or its hypotheses.
- Before registration, I ran one script on development data only: the power check. It didn't print a mean, win rate or other performance figure. Their outputs are in 'results/'.
- The rule was fully specified, and the code committed, before the power check ran.

## 13. Limitations

- 1-minute bars don't show whether the high or low came first, so when a bar reaches both stop and target, the stop is assumed (pessimistic choice).
- Fills are assumed at the bar's close (entry), at the stop or target price, or at the open after a gap. Slippage beyond the 2-tick cost isn't modelled.
- Session VWAP from 18:00 differs from the regular-hours VWAP many traders watch. Results may not carry over to that version of VWAP.
- About 12 trades per session means the rule trades often. Execution in practice may be harder than this tests assumes (however, it is easy to automate).
