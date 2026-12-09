"""
src/data.py

Loads NQ 1-minute bars as full sessions (18:00 to 16:59 New York Time), applies the cleaning rule
and adds the session VWAP and its volume-weighted standard deviation (sigma).

Cleaning rule:
    keep a session if it has at least 1,300 bars and its last bar is at or after 16:00.
"""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "NASDAQ100_futures_1m_2016-11-27_2026-11-27.csv"
TIME_COLUMN = "time"
TZ = 'America/New_York'
TICK = 0.25
SESSION_START_HOUR = 18
SESSION_MINUTES = 23 * 60
MIN_BARS = 1300
LAST_BAR_FROM = 22 * 60
PERIODS = {"development": ("2016-11-28", "2023-11-27"),
           "holdout": ("2023-11-27", "2026-11-25")}


def add_vwap_bands(df):
    """Session VWAP and sigma from typical price, both reset at 18:00. Each value uses bars
    up to and including that bar, so it is known at the bar's close."""
    typical_price = (df["high"] + df["low"] + df["close"]) / 3
    by = df["session"]
    cum_volume = df["volume"].groupby(by).cumsum().replace(0, np.nan)
    vwap = (typical_price * df["volume"]).groupby(by).cumsum() / cum_volume
    # variance = (average of squares) - (square of average)
    var = (typical_price ** 2 * df["volume"]).groupby(by).cumsum() / cum_volume - vwap ** 2
    return df.assign(vwap=vwap, sigma=np.sqrt(var.clip(lower=0)))


def load_sessions(period="development", verbose=True):
    start, end = PERIODS[period]
    raw = pd.read_csv(DATA_FILE)
    ts = pd.to_datetime(raw[TIME_COLUMN], utc=True).dt.tz_convert(TZ)
    df = raw.set_index(ts).sort_index()[["open", "high", "low", "close", "volume"]]

    df["session"] = pd.to_datetime((df.index + pd.Timedelta(hours=24 - SESSION_START_HOUR)).date)
    df = df[(df["session"] >= start) & (df["session"] < end)]

    clock = df.index.hour * 60 + df.index.minute
    # 18:00 refers to minute 0; 17:59 refers to minute 1439
    df["minute"] = (clock - SESSION_START_HOUR * 60) % (24 * 60) # % wraps negatives around
    # Removes bar from 17:00 to 17:59
    df = df[df["minute"] < SESSION_MINUTES]

    per = df.groupby("session")["minute"].agg(["size", "max"])
    keep = per[(per["size"] >= MIN_BARS) & (per["max"] >= LAST_BAR_FROM)].index
    if verbose:
        print(f"Period: {period}   Sessions: {len(per)}, Kept: {len(keep)}, Dropped: "
              f"{len(per) - len(keep)}")
    df = df[df["session"].isin(keep)]
    return add_vwap_bands(df)
