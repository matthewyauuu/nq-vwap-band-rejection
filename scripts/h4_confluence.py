"""
scripts/h4_confluence.py

H4: rejections where the band lines up with the prior session's value area do better.

Set PERIOD below, then run from the project root:
    python -m scripts.h4_confluence

Writes:
    results/H4_<period>.md          the test, the verdict and the description-only tables
    results/H4_<period>_trades.csv  every trade with its band level, VAH, VAL and group

For the holdout, the script refuses to run if results/H4_holdout.md already exists,
because the holdout is run only once.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import load_sessions
from src.features import prior_value_areas, roll_exclusion_sessions
from src.rule import run_rule
from src.stats import two_sample_test, verdict

PERIOD = "development"
ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15
CONFLUENCE_R = 0.2      # confluent: band within 0.2R of the prior VAH or VAL

RESULTS = Path(__file__).resolve().parents[1] / "results"


def touched_band_level(df, trades):
    """Price of the band each signal bar touched, as of the bar BEFORE the signal bar."""
    prev = df.groupby("session")[["vwap", "sigma"]].shift(1)
    prev = prev.reindex(pd.DatetimeIndex(trades["signal_time"]))
    return (prev["vwap"].to_numpy() - trades["side"].to_numpy() * trades["band"].to_numpy() *
            prev["sigma"].to_numpy())


def group_line(label, x):
    """One table line: group name, number of trades, mean net R."""
    # if len(x) has trades calculate mean, else return -
    mean = f"{x.mean():+.4f}" if len(x) else "-"
    return f"| {label} | {len(x)} | {mean} |"


def main():
    RESULTS.mkdir(exist_ok=True)
    out_md = RESULTS / f"H4_{PERIOD}.md"
    if PERIOD == "holdout" and out_md.exists():
        raise SystemExit(f"{out_md.name} already exists. The holdout is run once; not re-running.")

    df = load_sessions(PERIOD)
    trades = run_rule(df)

    # is each trade confluent?
    trades = trades.join(prior_value_areas(df), on="session")
    trades["band_level"] = touched_band_level(df, trades)
    one_r = (trades["entry"] - trades["stop"]).abs()
    dist_vah = (trades["band_level"] - trades["vah"]).abs()
    dist_val = (trades["band_level"] - trades["val"]).abs()
    trades["nearest"] = np.where(dist_vah <= dist_val, "VAH", "VAL")
    trades["dist_r"] = np.minimum(dist_vah, dist_val) / one_r
    trades["confluent"] = trades["dist_r"] <= CONFLUENCE_R

    # trades left out of H4
    no_prior = trades["vah"].isna()
    roll = trades["session"].isin(roll_exclusion_sessions(df["session"])) & ~no_prior
    trades["used"] = ~no_prior & ~roll
    t = trades[trades["used"]].copy()

    # registered test
    conf_day = t[t["confluent"]].groupby("session")["net_r"].mean()
    other_day = t[~t["confluent"]].groupby("session")["net_r"].mean()
    res = two_sample_test(conf_day, other_day, power=POWER, alpha=ALPHA)
    result, note = verdict(res["t"], res["ci_low"], res["ci_high"], MIN_EFFECT, "positive", ALPHA)
    if note == "significant in the opposite direction":
        note = "confluent trades do significantly worse"

    # description only
    conf, other = t[t["confluent"]], t[~t["confluent"]]
    expected = (((conf["side"] == -1) & (conf["nearest"] == "VAH")) | ((conf["side"] == 1) &
                                                                        (conf["nearest"] == "VAL")))
    lines_by_band = ["| Band | confluent trades | confluent mean net R | other trades | "
                     "other mean net R | difference |", "|---|---|---|---|---|---|"]
    for b in (1, 2):
        c = conf.loc[conf["band"] == b, "net_r"]
        o = other.loc[other["band"] == b, "net_r"]
        lines_by_band.append(f"| {b} | {len(c)} | {c.mean():+.4f} | {len(o)} | {o.mean():+.4f} | "
                             f"{c.mean() - o.mean():+.4f} |")

    lines = [
        f"# H4 result: {PERIOD}",
        "",
        f"Hypothesis: trades whose touched band is within {CONFLUENCE_R}R of the prior session's "
        "VAH or VAL have a higher mean net R per trade than other trades.",
        f"Test: Welch test on per-session means, two-sided, alpha {ALPHA} (pass if t >= 2.58), "
        f"99% interval, minimum effect {MIN_EFFECT}R.",
        "",
        "## Registered test",
        "",
        "| | |",
        "|---|---|",
        f"| Trades (confluent / other) | {len(conf)} / {len(other)} |",
        f"| Sessions (confluent / other) | {res['n_a']} / {res['n_b']} |",
        f"| Trades left out: no prior session | {int(no_prior.sum())} |",
        f"| Trades left out: roll-week Mon-Wed sessions | {int(roll.sum())} |",
        f"| Mean of per-session means, confluent | {res['mean_a']:+.4f} |",
        f"| Mean of per-session means, other | {res['mean_b']:+.4f} |",
        f"| Difference (confluent - other) | {res['diff']:+.4f} |",
        f"| Standard error | {res['se']:.4f} |",
        f"| t | {res['t']:+.2f} |",
        f"| 99% interval | {res['ci_low']:+.4f} to {res['ci_high']:+.4f} |",
        f"| MDE (80% power) | {res['mde']:.4f} |",
        f"| **Verdict** | **{result}**{' (' + note + ')' if note else ''} |",
        "",
        "## Description only (not tested; cannot change the verdict)",
        "",
        "Means here are per trade, not per session.",
        "",
        "Confluent trades by nearest level:",
        "",
        "| Nearest level | trades | mean net R |",
        "|---|---|---|",
        group_line("VAH", conf.loc[conf["nearest"] == "VAH", "net_r"]),
        group_line("VAL", conf.loc[conf["nearest"] == "VAL", "net_r"]),
        "",
        "Confluent trades by side of the level (expected: VAH for shorts, VAL for longs):",
        "",
        "| Side of the level | trades | mean net R |",
        "|---|---|---|",
        group_line("Expected", conf.loc[expected, "net_r"]),
        group_line("Opposite", conf.loc[~expected, "net_r"]),
        "",
        "Confluent vs other for band-1 and band-2 trades separately:",
        "",
        *lines_by_band,
    ]

    text = "\n".join(lines) + "\n"
    out_md.write_text(text, encoding="utf-8")
    trades.to_csv(RESULTS / f"H4_{PERIOD}_trades.csv", index=False)
    print(text)
    print(f"Saved {out_md.name} and H4_{PERIOD}_trades.csv in results/")


if __name__ == "__main__":
    main()
