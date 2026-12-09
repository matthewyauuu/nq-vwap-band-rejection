"""
scripts/power_check.py

Power check, DEVELOPMENT DATA ONLY, run before any hypothesis is registered.

It runs the rule and the H2 control, then prints ONLY what is needed to judge whether each
test can detect the minimum effect worth trading (0.15R net per trade):
    trade counts, group sizes, the spread of results, standard errors and MDEs,
    and the size of costs relative to 1R.
It never prints a mean, a win rate, exit reasons or anything else that shows how the rule did.
"""
from statistics import NormalDist
import numpy as np
import pandas as pd

from src.data import load_sessions
from src.features import (ADX_LOW_BELOW, adx_5min, adx_at, in_session_window, prior_value_areas,
                          roll_exclusion_sessions)
from src.rule import ENTRY_FIRST, ENTRY_LAST, random_control, run_rule
from src.stats import clustered_mean_test, two_sample_test

ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15
CONFLUENCE_R = 0.2      # H4: band within 0.2R of prior VAH or VAL


def checks(trades, control):
    """Mechanical checks on the trade lists. They look at rules, not results."""
    problems = []
    if trades.empty:
        return ["no trades"]
    m = (trades["entry_time"].dt.hour * 60 + trades["entry_time"].dt.minute - 18 * 60) % 1440
    if not m.between(ENTRY_FIRST, ENTRY_LAST).all():
        problems.append("entry outside 19:00-15:00")
    if not (trades["risk_ticks"] > 0).all():
        problems.append("risk not positive")
    if not (trades["exit_i"] > trades["entry_i"]).all():
        problems.append("exit not after entry")
    if trades.loc[trades["band"] == 1, "break_even"].any():
        problems.append("break-even used on a band-1 trade")
    for _, d in trades.groupby("session"):
        if (d["entry_i"].to_numpy()[1:] <= d["exit_i"].to_numpy()[:-1]).any():
            problems.append("overlapping positions")
            break
    if not (control["risk_ticks"] > 0).all():
        problems.append("control risk not positive")
    return problems


def mde_line(label, se, n_text):
    mde = (NormalDist().inv_cdf(1 - ALPHA / 2) + NormalDist().inv_cdf(POWER)) * se
    ok = "yes" if mde <= MIN_EFFECT else "NO"
    print(f"   {label:<44} {n_text:<34} SE {se:.4f}R   MDE {mde:.3f}R   "
          f"can detect {MIN_EFFECT}R? {ok}")


def group_test(label, trades, mask):
    """Welch test on per-session group means (a session can contribute to both groups)."""
    a = trades[mask].groupby("session")["net_r"].mean()
    b = trades[~mask].groupby("session")["net_r"].mean()
    if len(a) < 3 or len(b) < 3:
        print(f"   {label}: too few sessions ({len(a)} and {len(b)})")
        return
    res = two_sample_test(a, b, power=POWER, alpha=ALPHA)
    mde_line(label, res["se"], f"{mask.sum()} vs {(~mask).sum()} trades; "
                               f"{len(a)} vs {len(b)} sessions")


def main():
    df = load_sessions("development")
    trades = run_rule(df)
    control = random_control(df)

    problems = checks(trades, control)
    if problems:
        print("CHECKS FAILED:", problems)
        return
    print("Checks passed.\n")

    sessions = df["session"].nunique()
    per_day = trades.groupby("session").size()
    print("TRADES (development)")
    print(f"   kept sessions {sessions}; sessions with a trade {len(per_day)}; trades {len(trades)}")
    print(f"   trades per session with a trade: median {per_day.median():.0f}, max {per_day.max()}")
    print(f"   band-1 {(trades['band'] == 1).sum()}, band-2 {(trades['band'] == 2).sum()}; "
          f"long {(trades['side'] == 1).sum()}, short {(trades['side'] == -1).sum()}")
    hours = trades["entry_time"].dt.hour.value_counts().reindex(
        [(18 + h) % 24 for h in range(1, 22)], fill_value=0)
    print("   entries by hour (New York):", " ".join(f"{h:02d}:{n}" for h, n in hours.items()))

    print("\nSIZE OF 1R AND OF COSTS (known at entry)")
    print(f"   1R in ticks: median {trades['risk_ticks'].median():.1f}, "
          f"10th percentile {trades['risk_ticks'].quantile(0.10):.1f}")
    print(f"   cost per trade in R: median {trades['cost_r'].median():.3f}, "
          f"90th percentile {trades['cost_r'].quantile(0.90):.3f}; "
          f"trades where cost alone exceeds {MIN_EFFECT}R: {(trades['cost_r'] > MIN_EFFECT).mean():.1%}")
    print(f"   spread of net R per trade (SD): {trades['net_r'].std(ddof=1):.3f}")

    print(f"\nPOWER (alpha {ALPHA} two-sided, i.e. |t| >= 2.58; power {POWER:.0%}; "
          f"minimum effect {MIN_EFFECT}R net per trade)")
    h1 = clustered_mean_test(trades["net_r"], trades["session"], power=POWER, alpha=ALPHA)
    mde_line("H1 rule, mean net R per trade", h1["se"], f"{h1['n']} trades, {h1['n_groups']} sessions")

    real_day = trades.groupby("session")["net_r"].mean()
    ctrl_day = control.groupby("session")["net_r"].mean()
    both = real_day.index.intersection(ctrl_day.index)
    d = real_day[both] - ctrl_day[both]
    mde_line("H2 rule minus random control (paired)", d.std(ddof=1) / np.sqrt(len(d)),
             f"{len(d)} sessions; {len(control)} control trades")

    adx = adx_at(adx_5min(df), pd.DatetimeIndex(trades["signal_time"]))
    has_adx = ~np.isnan(adx)
    low = adx < ADX_LOW_BELOW
    group_test("H3 low ADX minus high ADX", trades[has_adx], pd.Series(low[has_adx],
                                                                       index=trades.index[has_adx]))
    if (~has_adx).any():
        print(f"      ({(~has_adx).sum()} trades without an ADX value were left out)")

    va = prior_value_areas(df)
    t4 = trades.join(va, on="session")
    risk = (t4["entry"] - t4["stop"]).abs()
    # the band the signal bar touched, as of the bar before it (the same values the rule used)
    prev = df.groupby("session")[["vwap", "sigma"]].shift(1).loc[t4["signal_time"]]
    band_level = prev["vwap"].to_numpy() - t4["side"].to_numpy() * t4["band"].to_numpy() * prev["sigma"].to_numpy()
    dist = np.minimum(np.abs(band_level - t4["vah"].to_numpy()), np.abs(band_level - t4["val"].to_numpy()))
    rolls = roll_exclusion_sessions(df["session"])
    usable = t4["vah"].notna() & ~t4["session"].isin(rolls)
    confluent = pd.Series(dist <= CONFLUENCE_R * risk.to_numpy(), index=t4.index)
    group_test("H4 confluent minus other touches", t4[usable], confluent[usable])
    print(f"      ({(~usable).sum()} trades left out: first session or roll-week Mon-Wed sessions)")

    inside = pd.Series(in_session_window(pd.DatetimeIndex(trades["entry_time"])), index=trades.index)
    group_test("H5 session-open windows minus other times", trades, inside)


if __name__ == "__main__":
    main()
