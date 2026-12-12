# Results — flaw detection on labelled synthetic backtests

**Reviewer:** keyless rule checks (`btreview.checks`). **Data:** synthetic backtests from
`btreview.data.make_backtest`, every flaw combination except the impossible pairing of `tiny` with
`lookahead` (see below), several seeds each. **Measured with** `uv run btreview eval`; deterministic.

| metric | value |
|--------|-------|
| backtests | 60 |
| recall (injected flaws caught) | 1.000 (0 missed) |
| precision (no false alarms) | 1.000 (0 false alarms) |
| exact-match (whole finding set correct) | 1.000 |

## Look-ahead significance separation (measured)

| sample | clean signal↔return \|t\| | leaked signal↔return \|t\| |
|--------|---------------------------|----------------------------|
| full (n=300) | ≤ 2.75 | ≥ 20.3 |
| tiny (n=15) | up to 4.16 | down to 2.82 (overlaps) |

At full length the two are cleanly separated (cutoff |t|>6). At n=15 they overlap, so the look-ahead
test **abstains below 30 bars** and the reviewer reports `tiny` instead — you cannot assess look-ahead
on a backtest too small to assess. This is why the eval does not combine `tiny` with `lookahead`.

## How to read this

These are **synthetic, injected** flaws, unambiguous by construction — so 100% recall/precision means
the detectors are *correct*, not that auditing real backtests is easy. Borderline real-world cases
(marginal costs, mild overfitting, survivorship) are out of scope.

## Gate

`btreview eval --check` fails below 1.0 recall or 1.0 precision. Current: PASS (0 missed, 0 false alarms).
