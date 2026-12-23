"""
scripts/h2_control.py

H2: the rule's signal beats a random entry in the same zone (hypotheses/H2_random_control.md).

Set PERIOD below, then run from the project root:
    python -m scripts.h2_control

Writes:
    results/H2_<period>.md                  the test, the verdict and the description-only tables
    results/H2_<period>_sessions.csv        per session: rule mean, control mean, difference
    results/H2_<period>_control.csv         every control trade, one row each

For the holdout, the script refuses to run if results/H2_holdout.md already exists,
because the holdout is run only once.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import load_sessions
from src.rule import random_control, run_rule
from src.stats import clustered_mean_test, verdict

PERIOD = "development"
ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15
BIN = 0.25
MIN_BIN_TRADES = 30

RESULTS = Path(__file__).resolve().parents[1] / "results"


def entry_distance(df, trades):
    """|entry - VWAP| / sigma at the entry bar, using that bar's VWAP and sigma (same value the
    stop was set from)."""
    # picks out bar at each time
    at_entry = df[["vwap", "sigma"]].reindex(pd.DatetimeIndex(trades["entry_time"]))
    return (np.abs(trades["entry"].to_numpy() - at_entry["vwap"].to_numpy()) /
            at_entry["sigma"].to_numpy())


def distance_bin(dist):
    """0.25-sigma bins from 0 to 2 sigma; anything beyond 2 sigma goes in one last bin.
    Bins include their upper edge, so exactly 1.00 sigma is in 0.75-1.00 (as in the control).
    """
    edges = list(np.arange(0, 2 + BIN / 2, BIN)) + [np.inf]
    # names: "0.25-0.50"; a = lower edge, b = upper edge
    labels = [f"{a:.2f}-{b:.2f}" for a, b in zip(edges[:-2], edges[1:-1])] + ["over 2.00"]
    # right=True: each bin includes its upper edge
    return pd.cut(dist, edges, labels=labels, right=True, include_lowest=True)


def main():
    RESULTS.mkdir(exist_ok=True)
    out_md = RESULTS / f"H2_{PERIOD}.md"
    if PERIOD == "holdout" and out_md.exists():
        raise SystemExit(f"{out_md.name} already exists. The holdout is run once; not re-running.")

    df = load_sessions(PERIOD)
    trades = run_rule(df)
    control = random_control(df)

    # --- registered tests ---
    rule_day = trades.groupby("session")["net_r"].mean()
    ctrl_day = control.groupby("session")["net_r"].mean()
    # sessions are only used if each group has at least one trade
    # both stores a list of dates where both groups have at least a trade
    both = rule_day.index.intersection(ctrl_day.index)
    d = rule_day[both] - ctrl_day[both]

    res = clustered_mean_test(d.to_numpy(), np.asarray(both), power=POWER, alpha=ALPHA)
    result, note = verdict(res["t"], res["ci_low"], res["ci_high"], MIN_EFFECT, "positive", ALPHA)
    # what t <= -2.58 means for H2
    if note == "significant in the opposite direction":
        note = "the control significantly beats the rule"

    # --- description ---
    lines_band = ["| Band | rule trades | rule mean net R | control trades | control mean net R | "
                  "difference |", "|---|---|---|---|---|---|"]
    for b in (1, 2):
        r, c = trades.loc[trades["band"] == b, "net_r"], control.loc[control["band"] == b, "net_r"]
        lines_band.append(f"| {b} | {len(r)} | {r.mean():+.4f} | {len(c)} | {c.mean():+.4f} | "
                          f"{r.mean() - c.mean():+.4f} |")

    per_session = control.groupby("session").size()

    # adding a row dist_bin the trade belongs in for comparison
    trades["dist_bin"] = distance_bin(entry_distance(df, trades))
    control["dist_bin"] = distance_bin(entry_distance(df, control))

    lines_dist = ["| Band | Distance (sigma) | rule share | control share |",
                  "|---|---|---|---|"]
    lines_match = ["| Band | Distance (sigma) | rule trades | rule mean net R | control trades | "
                   "control mean net R | difference |", "|---|---|---|---|---|---|---|"]
    matched_rule_trades = 0
    for b in (1, 2):
        rb, cb = trades[trades["band"] == b], control[control["band"] == b]
        # normalize=True turns counts into (count / total)
        r_share = rb["dist_bin"].value_counts(normalize=True, sort=False)
        c_share = cb["dist_bin"].value_counts(normalize=True, sort=False)
        # loops through each bin
        for bin_ in r_share.index:
            if r_share[bin_] == 0 and c_share.get(bin_, 0) == 0:
                continue        # empty in both groups, leave out
            lines_dist.append(f"| {b} | {bin_} | {r_share[bin_]:.1%} | {c_share[bin_]:.1%} |")
            r = rb.loc[rb["dist_bin"] == bin_, "net_r"]
            c = cb.loc[cb["dist_bin"] == bin_, "net_r"]
            if len(r) >= MIN_BIN_TRADES and len(c) >= MIN_BIN_TRADES:
                matched_rule_trades += len(r)
                lines_match.append(f"| {b} | {bin_} | {len(r)} | {r.mean():+.4f} | {len(c)} | "
                                   f"{c.mean():+.4f} | {r.mean() - c.mean():+.4f} |")

    lines = [
        f"# H2 result: {PERIOD}",
        "",
        "Hypothesis: per session, the rule's mean net R per trade is higher than a random-entry"
        " control's.",
        f"Test: paired by session, two-sided, alpha {ALPHA} (pass if t >= 2.58), 99% interval, "
        f"minimum effect {MIN_EFFECT}R.",
        "",
        "## Registered test",
        "",
        "| | |",
        "|---|---|",
        f"| Sessions (with both rule and control trades) | {res['n']} |",
        f"| Rule trades / control trades | {len(trades)} / {len(control)} |",
        f"| Mean of per-session rule means | {rule_day[both].mean():+.4f} |",
        f"| Mean of per-session control means | {ctrl_day[both].mean():+.4f} |",
        f"| Mean difference (rule - control) | {res['mean']:+.4f} |",
        f"| Standard error | {res['se']:+.4f} |",
        f"| t | {res['t']:+.2f} |",
        f"| 99% interval | {res['ci_low']:+.4f} to {res['ci_high']:+.4f} |",
        f"| MDE (80% power) | {res['mde']:.4f} |",
        f"| Verdict | {result}{' (' + note + ')' if note else ''} |",
        "",
        "## Description only (cannot change the verdict)",
        "",
        "By band (control band set by distance: 0-1 sigma is band-1, 1-2 sigma is band-2). "
        "Means here are per trade, not per session:",
        "",
        *lines_band,
        "",
        f"Control trades per session: median {per_session.median():.0f}, min {per_session.min()}"
        f", max {per_session.max()}",
        "",
        "Entry distance from VWAP, |entry - VWAP| / sigma at the entry bar (share of each"
        " group's trades in that band):",
        "",
        *lines_dist,
        "",
        f"Distance-matched comparison (bins matched on band and {BIN} sigma distance; only bins "
        f"with at least {MIN_BIN_TRADES} trades in both groups):",
        "",
        *lines_match,
        "",
        f"Rule trades in a compared bin: {matched_rule_trades} of {len(trades)} "
        f"({matched_rule_trades / len(trades):.1%})",
    ]

    text = "\n".join(lines) + "\n"
    out_md.write_text(text, encoding="utf-8")
    pd.DataFrame({"session": both, "rule_mean": rule_day[both].to_numpy(),
                  "control_mean": ctrl_day[both].to_numpy(), "difference": d.to_numpy()}
                 ).to_csv(RESULTS / f"H2_{PERIOD}_sessions.csv", index=False)
    control.to_csv(RESULTS / f"H2_{PERIOD}_controls.csv", index=False)
    print(text)
    print(f"Saved {out_md.name}, H2_{PERIOD}_sessions.csv and H2_{PERIOD}_controls.csv in "
          f"results/")


if __name__ == "__main__":
    main()
