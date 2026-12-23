"""
scripts/h1_baseline.py

H1: the baseline rule earns more than zero net R per trade (hypotheses/H1_baseline_rule.md).

Writes:
    results/H1_<period>.md          the test, the verdict and the description-only tables
    results/H1_<period>_trades.csv  every trade, one row each

For the holdout, the script refuses to run if results/H1_holdout.md already exists,
because the holdout is run only once.
"""
from pathlib import Path

import pandas as pd

from src.data import load_sessions
from src.rule import no_stop_net_r, run_rule
from src.stats import clustered_mean_test, verdict

PERIOD = "development"
ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15

RESULTS = Path(__file__).resolve().parents[1] / "results"


def summary_table(trades, key, label, order=None):
    """Number of trades, share of trades and mean net R for each value of 'key'.
    Description only: no test is run on these."""
    g = trades.groupby(key)["net_r"]
    t = pd.DataFrame({"trades": g.size(), "share": g.size() / len(trades), "mean net R": g.mean()})
    # re-ordering, remove any index with no trades, so table doesn't have empty rows
    if order is not None:
        t = t.reindex([k for k in order if k in t.index])
    lines = [f"| {label}| trades | share | mean net R |", "|---|---|---|---|"]
    for k, row in t.iterrows():
        lines.append(f"| {k} | {row['trades']:.0f} | {row['share']:.1%} | {row['mean net R']:+.4f} "
                     f"|")
    return lines


def main():
    RESULTS.mkdir(exist_ok=True)
    out_md = RESULTS / f"H1_{PERIOD}.md"
    out_csv = RESULTS / f"H1_{PERIOD}_trades.csv"
    if PERIOD == "holdout" and out_md.exists():
        raise SystemExit(f"{out_md.name} already exists. The holdout is run once; not re-running.")

    df = load_sessions(PERIOD)
    trades = run_rule(df)

    # registered test
    res = clustered_mean_test(trades["net_r"], trades["session"], power=POWER, alpha=ALPHA)
    result, note = verdict(res["t"], res["ci_low"], res["ci_high"], MIN_EFFECT, "positive", ALPHA)

    # description only
    trades["gross_r"] = trades["net_r"] + trades["cost_r"]
    trades["side_name"] = trades["side"].map({1: "long", -1: "short"})
    trades["entry_hour"] = pd.DatetimeIndex(trades["entry_time"]).hour
    trades["year"] = pd.DatetimeIndex(trades["session"]).year
    trades["no_stop_net_r"] = no_stop_net_r(df, trades)
    band2 = trades[trades["band"] == 2]

    lines = [
        f"# H1 result: {PERIOD}",
        "",
        "Hypothesis: the baseline rule's mean net R per trade is greater than zero.",
        f"Test: session-clustered mean, two-sided, alpha {ALPHA} (pass if t >= 2.58), "
        f"99% interval, minimum effect {MIN_EFFECT}R.",
        "",
        "## Registered test",
        "",
        "| | |",
        "|---|---|",
        f"| Sessions | {res['n_groups']} |",
        f"| Trades | {res['n']} |",
        f"| Mean net R per trade | {res['mean']:+.4f} |",
        f"| Standard error | {res['se']:.4f} |",
        f"| t | {res['t']:+.2f} |",
        f"| 99% interval | {res['ci_low']:+.4f} to {res['ci_high']:+.4f} |",
        f"| MDE (80% power) | {res['mde']:.4f} |",
        f"| **Verdict** | **{result}**{' (' + note + ')' if note else ''} |",
        "",
        "## Description only (not tested; cannot change verdict)",
        "",
        f"Mean gross R per trade (before the 2-tick cost): {trades['gross_r'].mean():+.4f}",
        "",
        *summary_table(trades, "band", "Band"),
        "",
        *summary_table(trades, "side_name", "Side"),
        "",
        *summary_table(trades, "reason", "Exit reason"),
        "",
        f"Band-2 trades whose stop moved to break-even: {band2['break_even'].mean():.1%} "
        f"of {len(band2)}",
        "",
        "No-stop version (same entries; exit only at VWAP or the session's last bar; same 1R and "
        "cost):",
        "",
        "| | trades | mean net R |",
        "|---|---|---|",
        f"| All | {len(trades)} | {trades['no_stop_net_r'].mean():+.4f} |",
        *[f"| Band-{b} | {len(g)} | {g['no_stop_net_r'].mean():+.4f} |"
          for b, g in trades.groupby("band")],
        "",
        *summary_table(trades, "entry_hour", "Entry hour (New York)",
                       order=[(18 + k) % 24 for k in range(24)]),  # session order, 19:00 first
        "",
        *summary_table(trades, "year", "Session year"),
    ]

    text = "\n".join(lines) + "\n"
    out_md.write_text(text, encoding="utf-8")
    trades.drop(columns=["side_name"]).to_csv(out_csv, index=False)
    print(text)
    print(f"Saved {out_md.name} and {out_csv.name} in results/")


if __name__ == "__main__":
    main()
