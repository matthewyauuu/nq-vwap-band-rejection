# Summary: NQ VWAP band rejection rule
 
**The rule showed no edge.** None of the five pre-registered hypotheses was supported on development data (2016-11-28 to 2023-11-26), and all five were ruled out at the minimum effect worth trading (0.15R). The holdout was not used.
 
## The idea
 
When NQ touches a 1σ or 2σ band around its session VWAP and is pushed back, the rule trades the move back to VWAP. It enters after one confirming bar, with a fixed stop at the next band out. The full rule is in [H1_baseline_rule.md](hypotheses/H1_baseline_rule.md).
 
## Results
 
Results are in R, where 1R is the distance from entry to the original stop. They include a cost of 2 ticks per trade. A hypothesis needed \|t\| ≥ 2.58, which allows for testing five hypotheses.
 
| | Hypothesis | Estimate | t | 99% interval | Verdict |
|---|---|---|---|---|---|
| H1 | The rule makes money | −0.0632R | −12.50 | −0.0762 to −0.0502 | Ruled out; significantly loses |
| H2 | The rule beats random entries | −0.0365R | −7.06 | −0.0499 to −0.0232 | Ruled out; random entries did better |
| H3 | It does better when ADX is below 20 | −0.0703R | −5.36 | −0.1040 to −0.0365 | Ruled out; high ADX did better |
| H4 | It does better near the prior session's VAH or VAL | −0.0180R | −0.76 | −0.0790 to +0.0430 | Ruled out |
| H5 | It does differently around session opens | +0.0007R | +0.06 | −0.0285 to +0.0299 | Ruled out |
 
H1 is the mean per trade. H2 to H5 are differences between two groups. "Ruled out" means the 99% interval excludes an effect of 0.15R or more in the predicted direction (in either direction for H5).
 
The sample was 21,357 trades in 1,687 sessions. H1 could have detected an average as small as 0.017R, so this is a clear negative result, not a test that was too weak.
 
## What the descriptive results suggest
 
These were not tested, so they explain the results but don't prove anything.
 
- **Costs were most of the loss, but not all of it.** The average was −0.0158R before costs and −0.0632R after.
- **The stop was not the problem.** The same trades without a stop averaged −0.1208R.
- **No group rescued the rule.** Both bands, both directions and every year lost money on average. High-ADX trades lost less, but still lost.
 
## Holdout
 
The registered plan sent only supported hypotheses to the holdout (2023-11-27 to 2026-11-24). None was supported, so it was not run for this strategy.
 
## Limitations
 
- **The H2 control is not matched on time of day.** The rule trades more in the early evening, when costs are a larger share of 1R. Random entries are spread through the day. This may explain part of the H2 gap, so H2 shows that the signal had no advantage, not that it is harmful. This was noticed after the results.
- **ADX runs across contract rolls (H3).** The price jump at a roll can raise ADX for some hours. This affects about 28 of 1,687 sessions.
- **Minute bars hide the order of prices.** If a bar reached both the stop and the target, the stop was assumed.
- **Slippage beyond 2 ticks is not included,** so real results would probably be worse.
- **The holdout period was not completely unknown.** An earlier opening-range study used it, so some facts about it were known. They were not used to design this rule.
 
## Conclusion
 
This exact rule had no edge on NQ from 2016 to 2023. That does not show that every VWAP band strategy fails. Other entries, stops, targets or markets were not tested.
