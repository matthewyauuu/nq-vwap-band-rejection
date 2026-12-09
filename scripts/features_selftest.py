"""Hand-checked cases for src/features.py. Run: python -m scripts.features_selftest"""
import numpy as np
import pandas as pd

from src.features import adx_5min, in_session_window, roll_exclusion_sessions, value_area

# Value area: volume 10 at 100, 50 at 101 (POC), 20 at 102, 5 at 103, 15 at 99. Total 100.
# From the POC (50): add 102 (20) -> 70; 70% reached. VAL = 101.0, VAH = 103.0 (top of the 102 bin).
s = pd.DataFrame({"high": [100.2, 101.2, 102.2, 103.2, 99.2], "low": [99.8, 100.8, 101.8, 102.8, 98.8],
                  "close": [100.0, 101.0, 102.0, 103.0, 99.0], "volume": [10, 50, 20, 5, 15]})
vah, val = value_area(s)
assert (vah, val) == (103.0, 101.0), (vah, val)

# ADX: a steady one-way trend should give a high ADX; a back-and-forth market a low one.
idx = pd.date_range("2017-01-03 09:30", periods=5 * 200, freq="1min", tz="America/New_York")
trend = pd.DataFrame({"open": np.arange(1000) * 0.5 + 100}, index=idx)
trend["close"] = trend["open"] + 0.5
trend["high"], trend["low"] = trend["close"] + 0.1, trend["open"] - 0.1
# chop: each 5-minute bar is shifted up or down by 0.5 in turn, so +DM and -DM take turns
shift = np.where(np.arange(1000) // 5 % 2 == 0, 0.0, 0.5)
chop = pd.DataFrame({"open": 101 + shift, "close": 102 + shift,
                     "high": 103 + shift, "low": 100 + shift}, index=idx)
assert adx_5min(trend).dropna().iloc[-1] > 50
assert adx_5min(chop).dropna().iloc[-1] < 20

# Session windows (local times): 19:30 New York in January is 09:30 Tokyo -> inside;
# 03:30 New York in July is 08:30 London -> inside; 12:00 New York -> outside.
t = pd.DatetimeIndex(["2017-01-10 19:30", "2017-07-10 03:30", "2017-07-10 12:00"]).tz_localize("America/New_York")
assert list(in_session_window(t)) == [True, True, False]

# Roll weeks: third Friday of March 2017 is 17 March, so Mon 13, Tue 14 and Wed 15 are excluded.
r = roll_exclusion_sessions(pd.Series(pd.to_datetime(["2017-03-01", "2017-03-31"])))
assert {pd.Timestamp("2017-03-13"), pd.Timestamp("2017-03-14"), pd.Timestamp("2017-03-15")} <= r
assert pd.Timestamp("2017-03-16") not in r
print("features: self-tests passed")
