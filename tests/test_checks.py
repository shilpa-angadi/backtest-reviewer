"""Each detector fires on its flaw and stays quiet otherwise."""

from __future__ import annotations

from btreview.checks import MIN_BARS_LOOKAHEAD, n_trades
from btreview.data import make_backtest
from btreview.review import flagged_codes


def _codes(flaws: set[str]) -> frozenset[str]:
    return flagged_codes(make_backtest(42, frozenset(flaws)))


def test_clean_backtest_has_no_findings() -> None:
    assert _codes(set()) == frozenset()


def test_each_flaw_is_detected() -> None:
    assert "lookahead" in _codes({"lookahead"})
    assert "nocost" in _codes({"nocost"})
    assert "nooos" in _codes({"nooos"})
    assert "tiny" in _codes({"tiny"})


def test_detectors_do_not_bleed() -> None:
    # a single-flaw backtest should flag exactly that flaw
    assert _codes({"nocost"}) == frozenset({"nocost"})
    assert _codes({"nooos"}) == frozenset({"nooos"})


def test_lookahead_abstains_on_tiny_sample() -> None:
    # a 15-bar clean-but-tiny backtest must NOT be flagged for look-ahead:
    # the correlation test cannot tell a leak from noise at that size.
    bt = make_backtest(42, frozenset({"tiny"}))
    assert len(bt.signals) < MIN_BARS_LOOKAHEAD
    assert "lookahead" not in flagged_codes(bt)
    assert "tiny" in flagged_codes(bt)


def test_n_trades_counts_position_changes() -> None:
    bt = make_backtest(42, frozenset())
    assert n_trades(bt) >= 20  # a full-length momentum strategy trades plenty
