"""
src/rule.py

The baseline VWAP-band rejection rule, and the random-entry control used by H2.

Short side (the long side is the mirror image). Bands are VWAP +/- k * sigma as of the
PREVIOUS bar's close.
  1. Signal bar: opens below the band, its high reaches the band, it closes back below the
     band, and its high stays below the next band out. Band reached: 1 sigma -> band-1 trade,
     2 sigma -> band-2 trade. A bar reaching 3 sigma gives no signal.
  2. Confirmation bar (the next bar): bearish and closing above VWAP. Otherwise the setup is
     cancelled; only a new signal bar can start a new setup.
  3. Entry at the confirmation bar's close, between 19:00 and 15:00.
  4. Stop fixed at entry: the 2-sigma level (band-1) or 3-sigma level (band-2) at entry.
  5. Band-2 only: at the close of a bar that touches the live 1-sigma band before VWAP is
     reached, the stop moves to entry, from the next bar on.
  6. Target: a bar reaching the previous bar's VWAP. Forced exit at the session's last bar.
  7. One position at a time. A bar opening beyond the stop exits at its open. If the stop and
     target are both reached in one bar, the stop counts. Cost: 2 ticks per round trip.
"""
import numpy as np
import pandas as pd

from src.data import TICK

COST_TICKS = 2
ENTRY_FIRST = 60
ENTRY_LAST = 21 * 60
N_RANDOM = 20


def _signal(i, o, h, l, c, vw, sg):
    """Return (side, band) for a signal on bar i, or None. side: -1 short, +1 long."""
    # Use vwap and standard deviation from previous bar, since vwap and std from current bar is
    # still developing
    v, s = vw[i-1], sg[i-1]
    if not (s > 0):
        return None
    u1, u2, u3 = v + s, v + 2 * s, v + 3 * s
    d1, d2, d3 = v - s, v - 2 * s, v - 3 * s
    short = 2 if (o[i] < u2 and h[i] >= u2 and c[i] < u2 and h[i] < u3) else \
        1 if (o[i] < u1 and h[i] >= u1 and c[i] < u1 and h[i] < u2) else 0
    long = 2 if (o[i] > d2 and l[i] <= d2 and c[i] > d2 and l[i] > d3) else \
        1 if (o[i] > d1 and l[i] <= d1 and c[i] > d1 and l[i] > d2) else 0
    if short and long:
        return None
    if short:
        return -1, short
    if long:
        return 1, long
    return None


def _simulate(side, band, entry, stop, start, o, h, l, c, vw, sg):
    """Walk forward from bar 'start' until stop, target or the session's last bar.
    Returns (exit_index, exit_price, reason, break_even_moved)."""
    n = len(c)
    cur_stop, moved = stop, False
    for bar in range(start, n):
        target = vw[bar - 1]    # live vwap as of previous bar close
        if side == -1:
            if o[bar] >= cur_stop:
                return bar, o[bar], "stop", moved
            if h[bar] >= cur_stop:
                return bar, cur_stop, "stop", moved
            if l[bar] <= target:
                return bar, min(o[bar], target), "target", moved
            # break even rule
            touched_1sigma = l[bar] <= vw[bar - 1] + sg[bar - 1]
        else:
            if o[bar] <= cur_stop:
                return bar, o[bar], "stop", moved
            if l[bar] <= cur_stop:
                return bar, cur_stop, "stop", moved
            if h[bar] >= target:
                return bar, max(o[bar], target), "target", moved
            touched_1sigma = h[bar] >= vw[bar - 1] - sg[bar - 1]
        if band == 2 and not moved and touched_1sigma:
            cur_stop, moved = entry, True
    return n - 1, c[n - 1], "forced", moved


def _arrays(s):
    return (s["open"].tolist(), s["high"].tolist(), s["low"].tolist(), s["close"].tolist(),
            s["vwap"].tolist(), s["sigma"].tolist(), s["minute"].tolist())


def _record(s, side, band, i, j, entry, stop, ex, reason, moved, exit_price):
    risk = abs(stop - entry)
    gross_r = side * (exit_price - entry) / risk
    return {"session": s["session"].iloc[0], "signal_time": s.index[i], "entry_time": s.index[j],
            "exit_time": s.index[ex], "side": side, "band": band, "entry": entry, "stop": stop,
            "exit": exit_price, "reason": reason, "break_even": moved, "risk_ticks": risk / TICK,
            "cost_r": COST_TICKS * TICK / risk, "net_r": gross_r - COST_TICKS * TICK / risk,
            "entry_i": j, "exit_i": ex}


def session_trades(s):
    """All trades of the rule in one session (a DataFrame slice for one session)."""
    o, h, l, c, vw, sg, m = _arrays(s)
    n, trades, i = len(c), [], 1
    while i < n - 1:
        sig = _signal(i, o, h, l, c, vw, sg)
        if sig is None:
            i += 1
            continue
        side, band = sig
        j = i + 1
        confirmed = (o[j] > c[j] > vw[j]) if side == -1 else (o[j] < c[j] < vw[j])
        if not confirmed or not (ENTRY_FIRST <= m[j] <= ENTRY_LAST) or j + 1 >= n:
            i = j
            continue
        entry = c[j]
        stop = vw[j] - side * (band + 1) * sg[j]
        if side * (entry - stop) <= 0:
            i = j
            continue
        ex, price, reason, moved = _simulate(side, band, entry, stop, j+1, o, h, l, c, vw, sg)
        trades.append(_record(s, side, band, i, j, entry, stop, ex, reason, moved, price))
        i = ex + 1  # one position at a time
    return trades


def run_rule(df):
    """Run session_trades on each session, and stack all trades into one DataFrame."""
    out = []
    for _, s in df.groupby("session", sort=True):
        out.extend(session_trades(s))
    return pd.DataFrame(out)


def random_control(df, n_random=N_RANDOM):
    """H2 control: in each session, up to 20 random minutes in the entry window. At each, the
    close's distance from VWAP decides the trade, with no touch, rejection or confirmation:
    0-1 sigma away -> fade toward VWAP with a band-1 stop (2 sigma); 1-2 sigma away -> band-2
    stop (3 sigma) and break-even; more than 2 sigma away -> no trade. Same exits and costs.
    Each session's draws use a fixed seed (its date), so the control can be repeated."""
    out = []
    for day, s in df.groupby("session", sort=True):
        o, h, l, c, vw, sg, m = _arrays(s)
        n = len(c)
        candidates = [k for k in range(n - 1) if ENTRY_FIRST <= m[k] <= ENTRY_LAST]
        if not candidates:
            continue
        rng = np.random.default_rng(int(day.strftime("%Y%m%d")))
        picks = rng.choice(candidates, size=min(n_random, len(candidates)), replace=False)
        for k in sorted(picks):
            if not (sg[k] > 0):
                continue
            d = (c[k] - vw[k]) / sg[k]
            if d == 0 or abs(d) > 2:
                continue
            side = -1 if d > 0 else 1
            band = 1 if abs(d) <= 1 else 2
            stop = vw[k] - side * (band + 1) * sg[k]
            ex, price, reason, moved = _simulate(side, band, c[k], stop, k + 1, o, h, l, c, vw, sg)
            out.append(_record(s, side, band, k, k, c[k], stop, ex, reason, moved, price))
    return pd.DataFrame(out)


def no_stop_net_r(df, trades):
    """H1 description only: the rule's own entries, but with no stop. Each trade exits only when a
    bar reaches the live VWAP (at VWAP, or at the open if the bar opens past it) or at the session's
    last bar. R and cost use the original 1R, so results are comparable with the real rule. Return
    a Series of net R, aligned with 'trades'."""
    # One empty slot per trade number
    out = pd.Series(np.nan, index=trades.index)
    # day is the trading day, s is the bars for that session
    for day, s in df.groupby("session", sort=True):
        # list of numbers corresponding to the trade number
        # trades' index are the trade number (i.e. trade 50)
        rows = trades.index[trades["session"] == day]
        if len(rows) == 0:
            continue
        o, h, l, c, vw, sg, m = _arrays(s)
        n = len(c)
        for r in rows:
            # taking information from the trades dataframe
            side, entry, j = trades.at[r, "side"], trades.at[r, "entry"], trades.at[r, "entry_i"]
            risk = abs(trades.at[r, "stop"] - entry)
            # close of the last bar
            exit_price = c[n-1]
            for b in range(j + 1, n):
                # live VWAP as of the last bar
                target = vw[b - 1]
                if side == -1 and l[b] <= target:
                    exit_price = min(o[b], target)
                    break
                if side == 1 and h[b] >= target:
                    exit_price = max(o[b], target)
                    break
            # add R of the no stop trade into an empty slot corresponding to the row
            out[r] = side * (exit_price - entry) / risk - COST_TICKS * TICK / risk
    return out
