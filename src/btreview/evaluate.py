"""Score the reviewer on a balanced, labelled synthetic set.

The set covers all 16 subsets of the four flaws (clean through all-four), several
seeds each, so recall, precision and exact-match are all measured against known
injected labels. Because the synthetic flaws are unambiguous by construction,
this measures the detectors' *correctness*, not robustness to borderline
real-world backtests (see README).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from btreview.data import make_backtest
from btreview.model import FLAWS
from btreview.review import flagged_codes


def _all_subsets() -> list[frozenset[str]]:
    # All flaw combinations except {tiny, lookahead} together: a backtest too small
    # to assess (tiny) is also too small to judge look-ahead, so the reviewer abstains
    # on look-ahead there (see checks.MIN_BARS_LOOKAHEAD). Pairing them would ask the
    # reviewer to detect something it honestly cannot, so those combinations are excluded.
    subsets: list[frozenset[str]] = []
    for r in range(len(FLAWS) + 1):
        for c in combinations(FLAWS, r):
            fs = frozenset(c)
            if "tiny" in fs and "lookahead" in fs:
                continue
            subsets.append(fs)
    return subsets


@dataclass(frozen=True)
class Case:
    injected: frozenset[str]
    detected: frozenset[str]

    @property
    def exact(self) -> bool:
        return self.injected == self.detected


@dataclass(frozen=True)
class EvalReport:
    cases: tuple[Case, ...]

    @property
    def tp(self) -> int:
        return sum(len(c.injected & c.detected) for c in self.cases)

    @property
    def fn(self) -> int:
        return sum(len(c.injected - c.detected) for c in self.cases)

    @property
    def fp(self) -> int:
        return sum(len(c.detected - c.injected) for c in self.cases)

    @property
    def recall(self) -> float:
        denom = self.tp + self.fn
        return self.tp / denom if denom else 1.0

    @property
    def precision(self) -> float:
        denom = self.tp + self.fp
        return self.tp / denom if denom else 1.0

    @property
    def exact_match_rate(self) -> float:
        return sum(c.exact for c in self.cases) / len(self.cases) if self.cases else 0.0


def run_eval(reps: int = 5) -> EvalReport:
    cases: list[Case] = []
    seed = 0
    for injected in _all_subsets():
        for _ in range(reps):
            seed += 1
            bt = make_backtest(seed, injected)
            cases.append(Case(injected=injected, detected=flagged_codes(bt)))
    return EvalReport(cases=tuple(cases))
