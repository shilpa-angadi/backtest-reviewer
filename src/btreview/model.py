"""A backtest "report" and the reviewer's findings."""

from __future__ import annotations

from dataclasses import dataclass

# The four flaws this reviewer detects. Also used as finding codes.
FLAWS = ("lookahead", "nocost", "nooos", "tiny")


@dataclass(frozen=True)
class Backtest:
    asset_returns: tuple[float, ...]  # underlying per-bar returns
    signals: tuple[int, ...]  # position held during bar t (-1/0/1)
    strategy_returns: tuple[float, ...]  # reported net per-bar strategy returns
    costs_bps: float  # per-unit-turnover transaction cost actually applied
    oos_sharpe: float | None  # reported out-of-sample Sharpe, None if no OOS split


@dataclass(frozen=True)
class Finding:
    code: str
    message: str
