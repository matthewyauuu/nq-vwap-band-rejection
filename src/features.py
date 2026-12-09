"""
src/features.py

Values used to sort trades into groups for H3 to H5. None of them uses data from after
the moment it is measured.
"""
from datetime import date, timedelta
import numpy as np
import pandas as pd

ADX_PERIOD = 14
ADX_LOW_BELOW = 20.0
VA_BIN = 1.0
VA_SHARE = 0.70
ROLL_MONTHS = [3, 6, 9, 12]
SESSION_WINDOWS = [("Asia/Tokyo", 9 * 60, 11 * 60),
                   ("Europe/London", 8 * 60, 10 * 60),
                   ("America/New_York", 9 * 60 + 30, 11 * 60)]


def adx_5min(df, n=ADX_PERIOD):
    """Wilder's ADX on 5-minute bars built from the 1-minute bars, one continuous series.
    The result is indexed by the time each 5-minute bar is COMPLETE."""
    bars = df[["open", "high", "low", "close"]].resample("5min", label='left', closed='left').agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    h, l, c = bars["high"], bars["low"], bars["close"]
    previous_close = c.shift(1)
    true_range = pd.concat([h - l, (h - previous_close).abs(), (l - previous_close).abs()],
                           axis=1).max(axis=1)
    up, down = h.diff(), -l.diff()
    plus_dm = pd.Series(np.where((up > down) & (up > 0), up, 0.0), index=bars.index)
    minus_dm = pd.Series(np.where((down > up) & (down > 0), down, 0.0), index=bars.index)

    # Wilder smoothing
    def wilder(s):
        return s.ewm(alpha=1 / n, adjust=False).mean()

    atr = wilder(true_range)
    # upward and downward movement as percentages
    plus_di, minus_di = 100 * wilder(plus_dm) / atr, 100 * wilder(minus_dm) / atr
    # compares plus_di and minus_di (0 if up and down movement are balanced; 100 if movement is
    # one way
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    adx = wilder(dx)
    # first 28 five minute bars of each period gets no value, since ADX is smoothed twice and needs
    # time to settle
    adx.iloc[:2 * n] = np.nan
    # index now means when ADX is known, not where it started
    adx.index = adx.index + pd.Timedelta(minutes=5)
    return adx


def adx_at(adx, times):
    """ADX of the last 5-minute bar complete by the close of each 1-minute bar in 'times'."""
    # time the signal bar closes
    known_by = times + pd.Timedelta(minutes=1)
    # np.searchsorted answers: at which position would x have to be inserted to keep the list in
    # order. Fast because list is sorted. -1 so it uses the previous ADX, not the ADX that its
    # developing
    pos = np.searchsorted(adx.index.values, known_by.values, side="right") - 1
    out = np.full(len(times), np.nan)
    # ok is an array with only true and false
    ok = pos >= 0
    out[ok] = adx.to_numpy()[pos[ok]]
    return out


def value_area(s, bin_size=VA_BIN, share=VA_SHARE):
    """VAH and VAL of one session: bar volume placed at the bar's typical prioce, in bins. Start
    at the POC and add the laregr neighbouring bin until 70% of volume is inside."""
    typical_price = (s["high"] + s["low"] + s["close"]) / 3
    vol = s["volume"].groupby(np.floor(typical_price / bin_size).astype(int)).sum()
    total = vol.sum()
    if total <= 0:
        return np.nan, np.nan
    idx = np.arrange(vol.index.min(), vol.index.max() + 1)
    v = vol.reindex(idx, fill_value=0).to_numpy()
    lo = hi = int(np.argmax(v))
    inside = v[lo]
    while inside < share * total:
        above = v[hi + 1] if hi + 1 < len(v) else -1
        below = v[lo - 1] if lo - 1 >= 0 else -1
        if above >= below:
            hi += 1
            inside += above
        else:
            lo -= 1
            inside += below
    return (idx[hi] + 1) * bin_size, idx[lo] * bin_size


def prior_value_areas(df):
    """For each session, the VAH and VAL of the previous kept session."""
    va = df.groupby("session").apply(lambda s: pd.Series(value_area(s), index=["vah", "val"]))
    return va.shift(1)


def roll_exclusion_sessions(sessions):
    """Monday, Tuesday and Wednesday sessions of the week of the third Friday of
    March, June, September and December, when the contract switches.

    Only for H4, since previous session's value area would be on the wrong contract.
    Added buffer (2 days) from the Monday of third Friday of March, June, September and December."""
    out = set()
    for y in range(sessions.min().year, sessions.max().year + 1):
        for m in ROLL_MONTHS:
            first = date(y, m, 1)
            third_friday = first + timedelta(days=(4 - first.weekday()) % 7 + 14)
            out.update(pd.Timestamp(third_friday - timedelta(days=k)) for k in (4, 3, 2))
    return out


def in_session_window(times):
    """True if a New York timestamp falls in the Asia, London or NY AM window (local times)."""
    inside = np.zeros(len(times), dtype=bool)
    for tz, start, end in SESSION_WINDOWS:
        local = times.tz_convert(tz)
        m = local.hour * 60 + local.minute
        inside |= (m >= start) & (m < end)
    return inside
