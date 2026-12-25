"""
scripts/h5_sessions.py

H5: the rule does differently around the major session opens (hypotheses/H5_session_opens.md).
No direction is predicted, so a significant difference either way counts.

Set PERIOD below, then run from the project root:
    python -m scripts.h5_sessions

Writes:
    results/H5_<period>.md
    results/H5_<period>_trades.csv

For the holdout, the script refuses to run if results/H5_holdout.md already exists,
because the holdout is run only once.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import load_sessions
from src.features import SESSION_WINDOWS, in_session_window
from src.rule import run_rule
from src.stats import two_sample_test, verdict

PERIOD = "development"
ALPHA = 0.01
POWER = 0.80
MIN_EFFECT = 0.15
WINDOW_NAMES = {"Asia/Tokyo": "Asia open", "Europe/London": "London open",
                "America/New_York": "New York AM"}

RESULTS = Path(__file__).resolve().parents[1] / "results"


def window_name(times):
    """Name of each window each New Yorkk time falls in, or "other times".
    Each window is checked in its own city's local time, start included, end excluded.
    """
    names = np.full(len(times), "Other times", dtype=object)
    for tz, start, end in SESSION_WINDOWS:
        local = times.tz_convert(tz)
        minute = local.hour * 60 + local.minute
        # only overwrite slots inside names that fall within the session windows
        # (minute >= start) & (minute < end) returns a list of True and False, names take that list
        # and input the session labels
        names[(minute >= start) & (minute < end)] = WINDOW_NAMES[tz]
    return names


def main():
    RESULTS.mkdir(exist_ok=True)
    out_md = RESULTS / f"H5_{PERIOD}.md"
    if PERIOD == "holdout" and out_md.exists():
        raise SystemExit(f"{out_md.name} already exists. The holdout is run once; not re-running.")

    df = load_sessions(PERIOD)
    trades = run_rule(df)

    # was each trade entered in a window
    entry_times = pd.DatetimeIndex(trades["entry_time"])
    trades["in_window"] = in_session_window(entry_times)
    trades["window"] = window_name(entry_times)

    # registered test
    in_day = trades[trades["in_window"]].groupby("session")["net_r"].mean()
    other_day = trades[~trades["in_window"]].groupby("session")["net_r"].mean()
    res = two_sample_test(in_day, other_day, power=POWER, alpha=ALPHA)
    result, note = verdict(res["t"], res["ci_low"], res["ci_high"], MIN_EFFECT, "either", ALPHA)
    if note == "difference is positive":
        note = "windows better"
    elif note == "difference is negative":
        note = "windows worse"

    # description only
    other_mean = trades.loc[~trades["in_window"], "net_r"].mean()
    lines_window = ["| Entry time | trades | share | mean net R | minus other times |",
                    "|---|---|---|---|---|"]
    # * unpacks each of the window names in WINDOW_NAMES
    for name in [*WINDOW_NAMES.values(), "Other times"]:
        x = trades.loc[trades["window"] == name, "net_r"]
        mean = f"{x.mean():+.4f}" if len(x) else "-"
        diff = f"{x.mean() - other_mean:+.4f}" if len(x) and name != "Other times" else "-"
        lines_window.append(f"| {name} | {len(x)} | {len(x) / len(trades):.1%} | {mean} | {diff} |")

    n_in = int(trades["in_window"].sum())
    lines = [
        f"# H5 result: {PERIOD}",
        "",
        "Hypothesis: trades entered around the major session opens have a different mean net R "
        "per trade than trades entered at other times (no direction predicted).",
        f"Test: Welch test on per-session means, two-sided, alpha {ALPHA} (pass if |t| >= 2.58), "
        f"99% interval, minimum effect {MIN_EFFECT}R in either direction.",
        "",
        "## Registered test",
        "",
        "| | |",
        "|---|---|",
        f"| Trades (in window / other times) | {n_in} / {len(trades) - n_in} |",
        f"| Sessions (in window / other times) | {res['n_a']} / {res['n_b']} |",
        f"| Mean of per-session means, in window | {res['mean_a']:+.4f} |",
        f"| Mean of per-session means, other times | {res['mean_b']:+.4f} |",
        f"| Difference (in window - other times) | {res['diff']:+.4f} |",
        f"| Standard error | {res['se']:.4f} |",
        f"| t | {res['t']:+.2f} |",
        f"| 99% interval | {res['ci_low']:+.4f} to {res['ci_high']:+.4f} |",
        f"| MDE (80% power) | {res['mde']:.4f} |",
        f"| **Verdict** | **{result}**{' (' + note + ')' if note else ''} |",
        "",
        "## Description only (not tested; cannot change the verdict)",
        "",
        "Each window separately (means per trade, not per session):",
        "",
        *lines_window,
        "",
        "A difference here is between times of day. It could come from volatility or, for the "
        "Asia window, from tight bands soon after the 18:00 reset, not from the opens themselves.",
    ]

    text = "\n".join(lines) + "\n"
    out_md.write_text(text, encoding="utf-8")
    trades.to_csv(RESULTS / f"H5_{PERIOD}_trades.csv", index=False)
    print(text)
    print(f"Saved {out_md.name} and H5_{PERIOD}_trades.csv in results/")


if __name__ == "__main__":
    main()
