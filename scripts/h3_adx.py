"""
scripts/h3_adx.py

H3: the rule does better when ADX is low.

Set PERIOD below, then run from the project root:
    python -m scripts.h3_adx

Writes:
    results/H3_<period>.md          the test, the verdict and the description only tables
    result/H3_<period>_trades.csv   every trade with its ADX at the signal bar

For the holdout, the script refuses to run if results/H3_holdout.md already exists,
because the holdout is run only once.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import load_sessions
from src.features import ADX_LOW_BELOW, adx_5min, adx_at
from src.rule import run_rule
from src.stats import two_sample_test, verdict

PERIOD = "development"
ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15

RESULTS = Path(__file__).resolve().parents[1] / "results"


def adx_band(adx):
    """Description only: ADX in bands. Each band includes its lower edge, so exactly 20 is in
    20-25, matching the test's split (low = below 20)."""
    # exclude upper bound (20 in 20-25 not 15-20)
    return pd.cut(adx, [0, 15, 20, 25, 30, np.inf], right=False,
                  labels=["below 15", "15-20", "20-25", "25-30", "30 and above"])


def main():
    RESULTS.mkdir(exist_ok=True)
    out_md = RESULTS / f"H3_{PERIOD}.md"
    if PERIOD == "holdout" and out_md.exists():
        raise SystemExit(f"{out_md.name} already exists. The holdout is run once; not re-running.")

    df = load_sessions(PERIOD)
    trades = run_rule(df)

    # ADX of the last 5-minute bar complete by the signal bar's close
    trades["adx"] = adx_at(adx_5min(df), pd.DatetimeIndex(trades["signal_time"]))
    no_adx = int(trades["adx"].isna().sum())
    t = trades[trades["adx"].notna()].copy()
    t["low_adx"] = t["adx"] < ADX_LOW_BELOW

    # registered test
    low_day = t[t["low_adx"]].groupby("session")["net_r"].mean()
    high_day = t[~t["low_adx"]].groupby("session")["net_r"].mean()
    res = two_sample_test(low_day, high_day, power=POWER, alpha=ALPHA)
    result, note = verdict(res["t"], res["ci_low"], res["ci_high"], MIN_EFFECT, "positive", ALPHA)
    if note == "significant in the opposite direction":
        note = "high-ADX trades do significantly better"

    # description only
    t["adx_band"] = adx_band(t["adx"])
    g = t.groupby("adx_band", observed=False)["net_r"]
    lines_bands = ["| ADX at signal bar | trades | share | mean net R |", "|---|---|---|---|"]
    for k in g.size().index:
        n = g.size()[k]
        mean = f"{g.mean()[k]:+.4f}" if n else "-"
        lines_bands.append(f"| {k} | {n} | {n / len(t):.1%} | {mean} |")

    lines_by_band = ["| Band | low-ADX trades | low-ADX mean net R | high-ADX trades | "
                     "high-ADX mean net R | difference |", "|---|---|---|---|---|---|"]
    for b in (1, 2):
        tb = t[t["band"] == b]
        lo, hi = tb.loc[tb["low_adx"], "net_r"], tb.loc[~tb["low_adx"], "net_r"]
        lines_by_band.append(f"| {b} | {len(lo)} | {lo.mean():+.4f} | {len(hi)} | {hi.mean():+.4f} "
                             f"| {lo.mean() - hi.mean():+.4f} |")

    lines = [
        f"# H3 result: {PERIOD}",
        "",
        f"Hypothesis: trades whose signal bar comes when ADX(14) on 5-minute bars is below "
        f"{ADX_LOW_BELOW:.0f} have a higher mean net R per trade than trades when ADX is "
        f"{ADX_LOW_BELOW:.0f} or above.",
        f"Test: Welch test on per-session means, two-sided, alpha {ALPHA} (pass if t >= 2.58), "
        f"99% interval, minimum effect {MIN_EFFECT}R.",
        "",
        "## Registered test",
        "",
        "| | |",
        "|---|---|",
        f"| Trades (low ADX / high ADX) | {int(t['low_adx'].sum())} / {int((~t['low_adx']).sum())} |",
        f"| Sessions (low ADX / high ADX) | {res['n_a']} / {res['n_b']} |",
        f"| Trades without an ADX value (left out) | {no_adx} |",
        f"| Mean of per-session means, low ADX | {res['mean_a']:+.4f} |",
        f"| Mean of per-session means, high ADX | {res['mean_b']:+.4f} |",
        f"| Difference (low - high) | {res['diff']:+.4f} |",
        f"| Standard error | {res['se']:.4f} |",
        f"| t | {res['t']:+.2f} |",
        f"| 99% interval | {res['ci_low']:+.4f} to {res['ci_high']:+.4f} |",
        f"| MDE (80% power) | {res['mde']:.4f} |",
        f"| **Verdict** | **{result}**{' (' + note + ')' if note else ''} |",
        "",
        "## Description only (not tested; cannot change the verdict)",
        "",
        "Mean net R per trade by ADX band:",
        "",
        *lines_bands,
        "",
        "Low vs high ADX for band-1 and band-2 trades separately (means per trade, not per session):",
        "",
        *lines_by_band,
    ]

    text = "\n".join(lines) + "\n"
    out_md.write_text(text, encoding="utf-8")
    trades.to_csv(RESULTS / f"H3_{PERIOD}_trades.csv", index=False)
    print(text)
    print(f"Saved {out_md.name} and H3_{PERIOD}_trades.csv in results/")


if __name__ == "__main__":
    main()
