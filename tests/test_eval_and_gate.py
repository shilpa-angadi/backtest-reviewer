"""The eval detects every injected flaw with no false alarms; the gate enforces it."""

from __future__ import annotations

from btreview.evaluate import Case, EvalReport, run_eval
from btreview.gate import check_gate


def test_eval_is_perfect_on_labelled_synthetic_set() -> None:
    report = run_eval(reps=3)
    assert report.recall == 1.0
    assert report.precision == 1.0
    assert report.fp == 0
    assert report.fn == 0


def test_eval_excludes_tiny_plus_lookahead() -> None:
    report = run_eval(reps=1)
    for c in report.cases:
        assert not ("tiny" in c.injected and "lookahead" in c.injected)


def test_gate_passes_on_clean_report_and_fails_on_a_false_alarm() -> None:
    good = EvalReport((Case(frozenset({"nocost"}), frozenset({"nocost"})),))
    assert check_gate(good).passed

    # a false alarm (detected something not injected) must fail the gate
    bad = EvalReport((Case(frozenset({"nocost"}), frozenset({"nocost", "lookahead"})),))
    result = check_gate(bad)
    assert not result.passed
    assert "false alarms 1" in result.reason
