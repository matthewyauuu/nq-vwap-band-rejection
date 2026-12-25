**Research log**
- 2026-12-08: All code committed before the power check. Self-tests pass. Power check (not yet run) uses development data only and prints no performance figures: only trade counts, 1R size, cost share, SD of net R, SE and MDE.
- 2026-12-08: Ran power_check.py on development sessions (1,807 sessions, 1,687 kept,
120 dropped; 21,357 trades). Output contains no means, win rates or exit reasons.
All five hypotheses have development MDE below 0.15R (H1 0.017R, H2 0.018R, H3 0.045R,
H4 0.105R, H5 0.039R). Scaled to the holdout's expected size, H4's MDE is about 0.16R
(about 73% power at 0.15R). Hypotheses not yet registered; any change after this point
is for power reasons only.
- 2026-12-08: H4 confluence zone widened from 0.1R to 0.2R after the power check, for power
reasons only. At 0.1R: 691 confluent trades, development MDE 0.105R, holdout about 0.161R
(about 73% power). At 0.2R: 1,411 confluent trades, development MDE 0.081R, holdout about
0.124R (about 94% power). No performance figures seen.
- 2026-12-08: Completed the documentation of H1 hypothesis in hypotheses/H1_baseline_rule.md
- 2026-12-09: Registered H2 (hypotheses/H2_random_control.md). Tests whether the rule's
signal beats a random fade from the same distance to VWAP. Control: up to 20 random one-minute bars per session in the 19:00-15:00
window, each session seeded by its own date. No H2 result has been computed.
- 2026-12-09: Registered H3 (hypotheses/H3_low_adx.md). Tests whether the rule earns more
when the market isn't trending. ADX is one continuous series across sessions (Wilder smoothing, 28-bar warm-up), read from the last 5-minute bar complete by the signal bar's close. Welch test on per-session means (a session can be in
both groups). Threshold of 20 is the convention, not fitted. No H3 result has been computed.
- 2026-12-10: Registered H4 (hypotheses/H4_value_area_confluence.md). Tests whether trades
do better when the band the signal bar touched lines up with the prior session's value
area: confluent if |band level - nearer of prior VAH and VAL| <= 0.2 x 1R. No H4 result
has been computed.
- 2026-12-10: Registered H5 (hypotheses/H5_session_opens.md). Tests whether the rule earns
a different amount when trades are entered around the major session opens: Asia
09:00-11:00 Tokyo, London 08:00-10:00 London, NY AM 09:30-11:00 New York, each in local
time (daylight saving handled by time-zone conversion), judged on the entry bar. No direction predicted, so significant value in either direction counts, holdout must show same sign to be confirmed. No H5 result has been computed.
- 2026-12-16: Added 2 description-only items to H2: entry distance from VWAP for rule and control trades (0.25σ bins, by band type), and a comparison of mean net R per trade within bins matched on band type and distance.
- 2026-12-16: Pre-registration complete and tagged as prereg-v1. H1-H5, the rule code, the
power check output and all description-only items are fixed from this commit. No script
has printed a mean, win rate or t-statistic for the rule. Any later change to a registered
file will be logged and explained.
- 2026-12-16: Added verdict() to src/stats.py: turns t and the 99% interval into the
registered four-way verdict (H1-H4 supported only if t >= +2.58; H5 if |t| >= 2.58).
Self-tests pass. Added no_stop_net_r() to src/rule.py for H1's description-only no-stop
version: each rule trade replayed with no stop, exiting at the live VWAP or the session's
last bar, measured with the original 1R and the 2-tick cost.
- 2026-12-18: Added scripts/h1_baseline.py. It runs H1's registered test and the
description-only tables and saves results/H1_<period>.md and
results/H1_<period>_trades.csv. For the holdout it refuses to run if H1_holdout.md
already exists. Not yet run on real data.
- 2026-12-18: Added scripts/h2_control.py. Runs H2's registered paired test (per-session
rule mean minus control mean, SE = SD of differences / sqrt(sessions). For the
holdout it refuses to run if H2_holdout.md already exists. Not yet run on real data.
- 2026-12-22: Added scripts/h3_adx.py. Runs H3's registered test: ADX(14) on 5minute bars read at each signal bar's close, low = below 20; Welch test on per session means (low minus high). Trades without ADX are left out. Not yet run on real data.
- 2026-12-23: Added scripts/h4_confluence.py. Runs H4's registered test: confluent if the
touched band (as of the bar before the signal bar) is within 0.2R of the prior kept
session's VAH or VAL. Not yet run on real data.
- 2026-12-24: Added scripts/h5_sessions.py. Runs H5's registered test: in window if the entry
bar falls in Asia 09:00-11:00 Tokyo, London 08:00-10:00 London or New York AM 09:30-11:00
New York. None has been run on real data.
- 2026-12-24: Project closed. Wrote SUMMARY.md and README.md. No hypothesis was supported on
development, so the holdout was not run for this strategy. No paper is planned.
