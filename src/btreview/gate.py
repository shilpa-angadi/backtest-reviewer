"""The gate: the reviewer must catch every injected flaw and raise no false alarms."""

from __future__ import annotations

from dataclasses import dataclass

from btreview.evaluate import EvalReport

MIN_RECALL = 1.0
MIN_PRECISION = 1.0


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reason: str


def check_gate(
    report: EvalReport, *, min_recall: float = MIN_RECALL, min_precision: float = MIN_PRECISION
) -> GateResult:
    passed = report.recall >= min_recall and report.precision >= min_precision
    reason = (
        f"recall {report.recall:.3f} (missed {report.fn}), "
        f"precision {report.precision:.3f} (false alarms {report.fp}), "
        f"exact-match {report.exact_match_rate:.3f} over {len(report.cases)} backtests"
    )
    return GateResult(passed=passed, reason=reason)
