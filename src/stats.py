"""
src/stats.py

Every function takes x = a pandas Series with ONE NUMBER PER TRADE
(i.e. each trade's profit in ticks), except max_drawdown, which takes an equity curve (running total)

Use:
    from src.stats import t_stat, profit_factor, summarise_trades
"""

import math
from statistics import NormalDist
import pandas as pd
import numpy as np


def win_rate(x):
    """Portion of trades that made money"""
    # (x>0) returns a boolean True or False, .mean() returns the portion of True (1)
    return (x > 0).mean()


def t_stat(x):
    """
    t-statistic of the mean: how many standard errors the average is away from zero.
    |t| < 2: can't tell it apart from luck.  |t| >= 3: stronger evidence.
    """
    n = len(x)
    if n < 2 or x.std() == 0:
        return float("nan")
    return x.mean() / (x.std() / math.sqrt(n))


def profit_factor(x):
    """Total won / total lost. Above 1 = profitable; 1 = break even"""
    gains = x[x > 0].sum()
    loses = -x[x < 0].sum()
    return gains/loses if loses > 0 else float("inf")


def max_drawdown(equity):
    """
    Worst drop from a peak. Equity = running total of profits (i.e. trades.cumsum())
    Returns a negative number (or 0 if curve never fell)

    .clip(lower=0) makes sure an early loss counts as a drawdown
    """
    peak = equity.cummax().clip(lower=0)
    return (equity - peak).min()


def min_detectable_effect(x, power=0.80, alpha=0.05):
    """
    Smallest true average edge this many trades could reliably detect.

    power=0.80: want to catch a real edge 80% of the time
    alpha=0.05:

    Alpha: produces a threshold value where 1-(alpha/2) of points on a bell curve produced
    by average profit per trade on a zero-edge strategy lies below it. If the strategy being tested
    produces an average above this threshold, it has an edge.

    Power: chance of catching a real edge, gives the MDE

    MDE: edge sizes that gets caught power percentage of the time
    """
    n = len(x)
    if n < 2:
        return float("nan")
    z_alpha = NormalDist().inv_cdf(1 - alpha / 2)
    z_power = NormalDist().inv_cdf(power)
    return (z_alpha + z_power) * x.std() / math.sqrt(n)


def summarise_trades(x):
    """All the main statistics for one column of trade results, as a dictionary"""
    return {
        "trades": len(x),
        "win_rate": win_rate(x),
        "mean": x.mean(),
        "median": x.median(),
        "std": x.std(),
        "t_stat": t_stat(x),
        "profit_factor": profit_factor(x),
        "max_drawdown": max_drawdown(x),
        "min_detectable_effect": min_detectable_effect(x),
    }


def two_sample_test(a, b, power=0.80, alpha=0.05):
    """Compare the means of two separate groups (different days, not paired).

    Uses the Welch standard error, which does not assume the two groups have the same spread:
        se = sqrt(var_a / n_a + var_b / n_b)

    Returns a dictionary with:
        n_a, n_b    : group sizes
        mean_a, mean_b
        diff        : mean_a - mean_b
        se          : standard error of the differences
        t_stat      : diff / se
        ci_low, ci_high   : 95% interval for the true difference (diff +- 1.96 se)
        mde         : smallest true difference caught with the given power
    """
    a = np.asarray(a, dtype=float)
    # asarray does the same as to_numpy except it accept more than just pandas objects
    b = np.asarray(b, dtype=float)
    n_a, n_b = len(a), len(b)
    if n_a < 2 or n_b < 2:
        raise ValueError("each group needs at least 2 values")

    mean_a, mean_b = a.mean(), b.mean()
    diff = mean_a - mean_b
    se = np.sqrt(a.var(ddof=1) / n_a + b.var(ddof=1) / n_b)

    nd = NormalDist()
    # z_ci is how many standard errors on either side
    z_ci = nd.inv_cdf(1 - alpha / 2)
    # how far above the bar must true edge sit for it to be detected (t >= 2) 80% of the time
    z_mde = nd.inv_cdf(1 - alpha / 2) + nd.inv_cdf(power)

    return {
        "n_a": n_a, "n_b": n_b,
        "mean_a": mean_a, "mean_b": mean_b,
        "diff": diff,
        "se": se,
        "t": diff / se,
        "ci_low": diff - z_ci * se,
        "ci_high": diff + z_ci * se,
        "mde": z_mde * se,
    }


def clustered_mean_test(values, groups, power=0.80, alpha=0.05):
    """Mean of 'values' with a standard error that treats each group (each session) as one block.

    Trades on the same day can move together, so they are not independent. The usual SE would be
    too small. Here the derivations from the overall mean are first added up within each group;
    the SE comes from those group sums:
        SE = sqrt( G/(G-1) * sum over groups of (sum of deviations in the group)^2 ) / n

    SE = SD of total / n
    SE = sqrt(variance of total) / n
    SE = sqrt(sum of all session's variance) / n
    SE = sqrt(sum over groups of (sum of deviations in the group)^2 ) / n

    With one value per group this equals the ordinary standard error s / sqrt(n).
    The interval uses the same alpha as the test (alpha 0.01 gives a 99% interval).
    """
    x = np.asarray(values, dtype=float)
    dev = x - x.mean()
    # sum of deviations per session
    sums = pd.Series(dev).groupby(np.asarray(groups)).sum().to_numpy()
    n, g = len(x), len(sums)
    se = np.sqrt(g / (g-1) * (sums ** 2).sum()) / n
    z = NormalDist().inv_cdf(1-alpha / 2)
    z_power = NormalDist().inv_cdf(power)
    mean = x.mean()
    return {"n": n, "n_groups": g, "mean": mean, "se": se, "t": mean / se,
            "ci_low": mean - z * se, "ci_high": mean + z * se, "mde": (z + z_power) * se}


def verdict(t, ci_low, ci_high, min_effect=0.15, direction="positive", alpha=0.01):
    """The registered four-way verdict, read from t and the interval (use the interval at the same
    alpha, e.g. 99% for alpha 0.01.

    direction="positive" (H1-H4): a larger value was predicted. Supported only if t >= +z.
    direction="either"   (H5):    no direction predicted. Supported if |t| >= z.
    Returns (verdict, note). The note flags a significant result against the prediction.
    """
    z = NormalDist().inv_cdf(1-alpha / 2)
    m = min_effect
    if direction == "positive":
        if t >= z:
            return ("Supported and worth trading" if ci_low >= m
                    else "Supported, below the minimum effect"), ""
        note = "significant in the opposite direction" if t <= -z else ""
        return ("Not supported, ruled out" if ci_high < m else "Not supported, inconclusive"), note
    if direction == "either":
        side = "positive" if t > 0 else "negative"
        if abs(t) >= z:
            worth = ci_low >= m or ci_high <= -m
            return ("Supported and worth trading" if worth else "Supported, below the minimum "
                                                                "effect"), f"difference is {side}"
        return ("Not supported, ruled out" if (ci_low > -m and ci_high < m) else "Not supported, "
                                                                                 "inconclusive"), ""
    raise ValueError("direction must be 'positive' or 'either'")


# Self-test
if __name__ == "__main__":
    def check(name, got, expected, tol=0.01):
        """Compare a result with the hand-worked answer (within a small tolerance)."""
        ok = abs(got - expected) <= tol
        print(f"{'OK  ' if ok else 'FAIL'} {name:<55} got {got:.4f}   expected {expected}")
        return ok

    results = []

    # Five trades: won 100 + 20 = 120, lost 40 + 40 + 40 = 120
    trades = pd.Series([100, -40, -40, 20, -40])
    results.append(check("win rate: 2 winners out of 5", win_rate(trades), 0.4))
    results.append(check("profit factor: won 120 / lost 120", profit_factor(trades), 1.0))
    results.append(check("t-stat: the mean is 0, so t = 0", t_stat(trades), 0.0))

    # Running total 100, 60, 20, 40, 0 -> peak 100, lowest after it 0 -> drawdown -100
    results.append(check("max drawdown: peak 100 then down to 0",
                         max_drawdown(trades.cumsum()), -100))

    # First trade loses: running total -50, -20, -30. The account started at 0,
    # so the worst drop is 0 -> -50
    results.append(check("max drawdown: first trade loses 50",
                         max_drawdown(pd.Series([-50, 30, -10]).cumsum()), -50))

    # Never falls: running total 10, 30, 60 -> drawdown 0
    results.append(check("max drawdown: never falls", max_drawdown(pd.Series([10, 20, 30]).cumsum()), 0))

    # t-stat by hand: [2, 4, 6] -> mean 4, std 2, n 3 -> t = 4 / (2 / sqrt(3)) = 3.4641
    results.append(check("t-stat: [2, 4, 6] -> 4 / (2 / sqrt 3)", t_stat(pd.Series([2, 4, 6])), 3.4641))

    # Profit factor with no losing trades -> infinity
    pf = profit_factor(pd.Series([5, 10]))
    ok = pf == float("inf")
    print(f"{'OK  ' if ok else 'FAIL'} {'profit factor: no losers -> infinity':<55} got {pf}   expected inf")
    results.append(ok)

    # MDE: 250 trades alternating +150 / -150 -> std about 150.3,
    # standard error 150.3 / sqrt(250) = 9.51, times 2.80 -> about 26.6
    noisy = pd.Series([150.0, -150.0] * 125)
    results.append(check("MDE: 250 trades, std 150 -> 2.8 x 9.51", min_detectable_effect(noisy), 26.6, tol=0.1))

    # MDE with 4x the trades should be half as big (square root rule)
    noisy4 = pd.Series([150.0, -150.0] * 500)
    results.append(check("MDE: 4x the trades -> half the MDE",
                         min_detectable_effect(noisy4) / min_detectable_effect(noisy), 0.5, tol=0.01))

    print(f"\n{sum(results)} of {len(results)} checks passed")

    def check2(name, got, expected, tol=1e-3):
        ok = abs(got - expected) <= tol
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: got {got:.4f}, expected {expected:.4f}")
        return ok


    print("two_sample_test self-tests")
    # Hand example: a = 1,2,3,4 (mean 2.5, var 1.6667); b = 0,0,1,1 (mean 0.5, var 0.3333)
    # se = sqrt(1.6667/4 + 0.3333/4) = sqrt(0.5) = 0.7071, t = 2 / 0.7071 = 2.8284
    r = two_sample_test([1, 2, 3, 4], [0, 0, 1, 1])
    results2 = [
        check2("difference", r["diff"], 2.0),
        check2("standard error", r["se"], 0.7071),
        check2("t", r["t"], 2.8284),
        check2("95% interval low", r["ci_low"], 2.0 - 1.96 * 0.7071, tol=2e-3),
        check2("95% interval high", r["ci_high"], 2.0 + 1.96 * 0.7071, tol=2e-3),
        check2("MDE is about 2.8 x se", r["mde"], 2.8 * 0.7071, tol=5e-3),
    ]
    # Swapping the groups flips the sign of the difference and t
    r_swap = two_sample_test([0, 0, 1, 1], [1, 2, 3, 4])
    results2.append(check2("swapped groups give -t", r_swap["t"], -2.8284))
    # Groups of different sizes: a = 2,4,6 (mean 4, var 4); b = 1,1,1,1,1,3 (mean 1.3333, var 0.6667)
    # se = sqrt(4/3 + 0.6667/6) = sqrt(1.4444) = 1.2019, t = 2.6667 / 1.2019 = 2.2188
    r_uneven = two_sample_test([2, 4, 6], [1, 1, 1, 1, 1, 3])
    results2.append(check2("uneven sizes: t", r_uneven["t"], 2.2188))
    print(f"  {sum(results2)} of {len(results2)} passed")

    def _self_test_clustered():
        rng = np.random.default_rng(1)
        x = rng.normal(0.1, 1.0, 50)
        one_each = clustered_mean_test(x, np.arange(50))
        assert abs(one_each["se"] - x.std(ddof=1) / np.sqrt(50)) < 1e-12  # equals ordinary SE
        doubled = clustered_mean_test(np.repeat(x, 2), np.repeat(np.arange(50), 2))
        assert abs(doubled["se"] - one_each["se"]) < 1e-12  # copies add no information
        assert abs(doubled["mean"] - x.mean()) < 1e-12
        a = clustered_mean_test([1, 2, 3, 4], ["a", "a", "b", "b"])  # hand-worked
        # mean 2.5; group sums of deviations: -2 and +2; SE = sqrt(2/1 * 8)/4 = 1.0
        assert abs(a["se"] - 1.0) < 1e-12 and abs(a["t"] - 2.5) < 1e-12
        print("clustered_mean_test: self-tests passed")


    def _self_test_verdict():
        v = lambda *a, **k: verdict(*a, **k)[0]
        # positive direction, z = 2.576 at alpha 0.01
        assert v(5.0, 0.20, 0.40) == "Supported and worth trading"
        assert v(5.0, 0.05, 0.25) == "Supported, below the minimum effect"
        assert v(5.0, 0.15, 0.30) == "Supported and worth trading"  # lower bound exactly 0.15
        assert v(1.0, -0.05, 0.10) == "Not supported, ruled out"
        assert v(1.0, -0.05, 0.20) == "Not supported, inconclusive"
        assert verdict(-4.0, -0.30, -0.10) == ("Not supported, ruled out",
                                               "significant in the opposite direction")
        assert v(2.57, 0.00, 0.20) == "Not supported, inconclusive"  # just below 2.576
        # no predicted direction (H5)
        assert v(-5.0, -0.40, -0.20, direction="either") == "Supported and worth trading"
        assert v(-5.0, -0.25, -0.05, direction="either") == "Supported, below the minimum effect"
        assert v(1.0, -0.10, 0.10, direction="either") == "Not supported, ruled out"
        assert v(1.0, -0.20, 0.10, direction="either") == "Not supported, inconclusive"
        print("verdict: self-tests passed")

    _self_test_clustered()
    _self_test_verdict()
