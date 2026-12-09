"""Hand-built cases for src/rule.py: each session is made by hand, with a known answer.
Run: python -m scripts.rule_selftest"""
import pandas as pd, numpy as np
from src.rule import session_trades


def make(bars, vw=100.0, sg=2.0):
    idx = pd.date_range("2017-01-02 20:00", periods=len(bars), freq="1min", tz="America/New_York")
    df = pd.DataFrame(bars, columns=["open","high","low","close"], index=idx)
    df["volume"]=100; df["vwap"]=vw; df["sigma"]=sg; df["session"]=pd.Timestamp("2017-01-03")
    df["minute"]=np.arange(120, 120+len(bars)); return df


flat=(100.5,100.6,100.4,100.5)


def check(name, bars, expect):
    t = session_trades(make(bars))
    got = [(r["side"], r["band"], r["entry"], r["exit"], r["reason"], round(r["net_r"],4)) for r in t]
    print("PASS" if got==expect else "FAIL", name, got)


check("A short band-1 to target", [flat,(101,102.2,100.9,101.5),(101.5,101.6,100.9,101.0),(101,101.2,99.9,100.2),flat],
      [(-1,1,101.0,100.0,"target",round((1.0-0.5)/3,4))])
check("B band-2, break-even, stopped at entry", [flat,(103,104.5,102.9,103.5),(103.5,103.6,103.1,103.2),(103,103.1,101.9,102.5),(102.5,103.3,102.4,103.0),flat],
      [(-1,2,103.2,103.2,"stop",round(-0.5/2.8,4))])
check("C bullish confirmation cancels", [flat,(101,102.2,100.9,101.5),(101.5,101.9,101.4,101.8),flat,flat], [])
check("D signal bar opened above band: none", [flat,(102.5,102.8,101.5,101.6),(101.6,101.7,101.0,101.1),flat], [])
check("E gap through stop", [flat,(101,102.2,100.9,101.5),(101.5,101.6,100.9,101.0),(105,105.5,104.8,105.2),flat],
      [(-1,1,101.0,105.0,"stop",round(-4/3-0.5/3,4))])
check("F long band-1 to target", [(99.5,99.6,99.4,99.5),(99,99.1,97.8,98.5),(98.5,99.1,98.4,99.0),(99,100.1,98.8,99.9),flat],
      [(1,1,99.0,100.0,"target",round((1.0-0.5)/3,4))])
check("G second signal while in a trade is ignored", [flat,(101,102.2,100.9,101.5),(101.5,101.6,100.9,101.0),
      (101,102.2,100.95,101.5),(101.5,101.6,100.95,101.05),(101,101.1,99.9,100.1),flat],
      [(-1,1,101.0,100.0,"target",round((1.0-0.5)/3,4))])
check("H forced exit at last bar", [flat,(101,102.2,100.9,101.5),(101.5,101.6,100.9,101.0),(101,101.3,100.7,101.2)],
      [(-1,1,101.0,101.2,"forced",round(-0.2/3-0.5/3,4))])
check("I stop and target same bar: stop counts", [flat,(101,102.2,100.9,101.5),(101.5,101.6,100.9,101.0),(101,104.2,99.5,100.0),flat],
      [(-1,1,101.0,104.0,"stop",round(-1-0.5/3,4))])
