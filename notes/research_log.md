**Research log**
- 2026-12-08: All code committed before the power check. Self-tests pass. Power check (not yet run) uses development data only and prints no performance figures: only trade counts, 1R size, cost share, SD of net R, SE and MDE.
- 2026-12-08: Ran power_check.py on development sessions (1,807 sessions, 1,687 kept,
120 dropped; 21,357 trades). Output contains no means, win rates or exit reasons.
All five hypotheses have development MDE below 0.15R (H1 0.017R, H2 0.018R, H3 0.045R,
H4 0.105R, H5 0.039R). Scaled to the holdout's expected size, H4's MDE is about 0.16R
(about 73% power at 0.15R). Hypotheses not yet registered; any change after this point
is for power reasons only.
