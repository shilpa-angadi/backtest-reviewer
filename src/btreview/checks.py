"""The individual audits. Each returns a Finding when it fires, else None."""

from __future__ import annotations

import math

from btreview.model import Backtest, Finding

LOOKAHEAD_T = 6.0  # |t| of corr(signal, same-bar return) above this => peeking
MIN_BARS_LOOKAHEAD = 30  # below this the correlation test can't tell a leak from noise
MIN_TRADES = 20  # fewer position changes than this => not enough sample


def _pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx == 0.0 or vy == 0.0:
        return 0.0
    return float(cov / (vx**0.5 * vy**0.5))


def n_trades(bt: Backtest) -> int:
    prev = 0
    count = 0
    for s in bt.signals:
        if s != prev:
            count += 1
        prev = s
    return count


def lookahead_tstat(bt: Backtest) -> float:
    """t-statistic of corr(signal, contemporaneous return). Large |t| => leakage."""
    corr = _pearson([float(s) for s in bt.signals], list(bt.asset_returns))
    n = len(bt.signals)
    if n < 3 or abs(corr) >= 1.0:
        return 0.0
    return corr * math.sqrt((n - 2) / (1 - corr * corr))


def check_lookahead(bt: Backtest) -> Finding | None:
    # Below MIN_BARS_LOOKAHEAD the test abstains: on a too-short series a leak and
    # small-sample noise are statistically indistinguishable, so the honest answer
    # is "sample too small to assess" — which the `tiny` check already reports.
    if len(bt.signals) < MIN_BARS_LOOKAHEAD:
        return None
    t = lookahead_tstat(bt)
    if abs(t) > LOOKAHEAD_T:
        return Finding(
            "lookahead",
            f"signal vs same-bar return is significant (t={t:+.1f}, |t|>{LOOKAHEAD_T:g}); "
            "the position appears to peek at data it should predict",
        )
    return None


def check_nocost(bt: Backtest) -> Finding | None:
    if bt.costs_bps == 0.0 and n_trades(bt) > 0:
        return Finding(
            "nocost",
            f"{n_trades(bt)} trades but 0 bps transaction cost; frictionless fills overstate returns",
        )
    return None


def check_nooos(bt: Backtest) -> Finding | None:
    if bt.oos_sharpe is None:
        return Finding("nooos", "no out-of-sample Sharpe reported; results may be in-sample only")
    return None


def check_tiny(bt: Backtest) -> Finding | None:
    trades = n_trades(bt)
    if trades < MIN_TRADES:
        return Finding("tiny", f"only {trades} trades (< {MIN_TRADES}); sample too small to be meaningful")
    return None


CHECKS = (check_lookahead, check_nocost, check_nooos, check_tiny)
