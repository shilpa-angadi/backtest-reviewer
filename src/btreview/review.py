"""Run every check over a backtest and collect the findings."""

from __future__ import annotations

from btreview.checks import CHECKS
from btreview.model import Backtest, Finding


def review(bt: Backtest) -> list[Finding]:
    findings = [c(bt) for c in CHECKS]
    return [f for f in findings if f is not None]


def flagged_codes(bt: Backtest) -> frozenset[str]:
    return frozenset(f.code for f in review(bt))
