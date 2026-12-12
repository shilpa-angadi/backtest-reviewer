"""Generate labelled synthetic backtests.

Each backtest is built so that its flaws are visible in the *data*, not in any
metadata flag — the reviewer must detect them the way it would on a real report:

- lookahead: the signal is sign(current-bar return), so the position is perfectly
  correlated with the same bar it is supposed to predict (a causal momentum signal
  is not). Detectable via corr(signal, contemporaneous return).
- nocost:    transaction costs are zero despite non-zero turnover.
- nooos:     no out-of-sample Sharpe is reported.
- tiny:      too few bars, hence too few trades to mean anything.
"""

from __future__ import annotations

import random

from btreview.model import Backtest


def _sign(x: float) -> int:
    return 1 if x > 0 else (-1 if x < 0 else 0)


def make_backtest(seed: int, flaws: frozenset[str]) -> Backtest:
    rng = random.Random(seed)
    n = 15 if "tiny" in flaws else 300
    asset = [rng.gauss(0.0, 0.01) for _ in range(n)]

    signals: list[int] = []
    for t in range(n):
        if "lookahead" in flaws:
            signals.append(_sign(asset[t]))  # peeks at the current bar -> leakage
        else:
            window = asset[max(0, t - 5) : t]  # strictly past bars -> causal
            signals.append(_sign(sum(window)))

    costs_bps = 0.0 if "nocost" in flaws else float(rng.choice([1, 2, 5]))
    cost_rate = costs_bps / 10_000.0

    strat: list[float] = []
    prev = 0
    for t in range(n):
        turn = abs(signals[t] - prev)
        strat.append(signals[t] * asset[t] - cost_rate * turn)
        prev = signals[t]

    oos_sharpe = None if "nooos" in flaws else round(rng.uniform(0.2, 0.8), 3)

    return Backtest(
        asset_returns=tuple(asset),
        signals=tuple(signals),
        strategy_returns=tuple(strat),
        costs_bps=costs_bps,
        oos_sharpe=oos_sharpe,
    )
