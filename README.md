# backtest-reviewer

[![CI](https://github.com/shilpa-angadi/backtest-reviewer/actions/workflows/ci.yml/badge.svg)](https://github.com/shilpa-angadi/backtest-reviewer/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A **keyless** reviewer that audits a trading backtest for four common ways a backtest lies, and is
measured on **labelled synthetic backtests** — so the detectors' accuracy is a number, not a claim.
No live data, no broker, no network; everything is deterministic and runs in CI.

> Synthetic data only. This repo does not connect to any trading system. It demonstrates the
> *reviewing* method on backtests whose flaws are injected and therefore known.

## Demo

<img src="assets/demo.svg" alt="backtest-reviewer demo" width="720">

```console
$ uv run btreview inspect --seed 1 --flaws lookahead,nocost
backtest seed=1 injected=['lookahead', 'nocost']
  bars=300 costs_bps=0.0 oos_sharpe=0.384 signal~return corr=+0.792
  [lookahead] signal vs same-bar return is significant (t=+22.4, |t|>6); the position appears to peek at data it should predict
  [nocost] 141 trades but 0 bps transaction cost; frictionless fills overstate returns
```

Two injected flaws in a synthetic backtest, each caught with the evidence that flagged it.


## What it checks

| code | the flaw | how it is detected (from the data, not a flag) |
|------|----------|-------------------------------------------------|
| `lookahead` | the signal peeks at data it is meant to predict | significance test on `corr(signal, same-bar return)` — a causal signal is ~uncorrelated; a leaked one is strongly correlated |
| `nocost` | frictionless fills (zero transaction cost despite trading) | cost is 0 bps while turnover > 0 |
| `nooos` | results may be in-sample only | no out-of-sample Sharpe reported |
| `tiny` | too few trades to mean anything | fewer than 20 position changes |

Each flaw is injected into a synthetic backtest so that it is visible in the series itself (a leaked
signal really is `sign(current-bar return)`, a frictionless run really has zero cost, etc.), and the
reviewer has to recover it the way it would on a real report.

## Results

Balanced labelled set — every flaw combination (clean through all-at-once), several seeds each,
measured with `uv run btreview eval`:

| metric | value |
|--------|-------|
| backtests | 60 |
| **recall** (injected flaws caught) | **1.000** (0 missed) |
| **precision** (no false alarms) | **1.000** (0 false alarms) |
| exact-match (whole finding set correct) | 1.000 |

This measures the detectors' **correctness** on unambiguous, injected flaws — not robustness to
borderline real-world backtests (mild overfitting, marginal costs), which is harder and out of scope.

### The honest caveat that shaped the design

The first version scored **precision 0.941 with 10 false alarms** — the look-ahead test was tripping on
the 15-bar `tiny` backtests. Measuring the `|t|` of the signal↔return correlation showed that **at
n=15 a real leak and small-sample noise overlap** (clean reached |t|=4.2, a true leak dipped to 2.8),
so the test genuinely cannot separate them there. The fix was principled, not a threshold tweak:

- the look-ahead test is now a **significance test** (|t| of the correlation), which at full length
  separates cleanly (clean |t| ≤ 2.8 vs leaked |t| ≥ 20);
- it **abstains below 30 bars** — on a too-short series the honest answer is "sample too small to
  assess", which the `tiny` finding already reports;
- the eval therefore **does not pair `tiny` with `lookahead`**: you cannot judge look-ahead on a
  backtest too small to judge, and the reviewer says so rather than guessing.

## Run it

```bash
uv sync
uv run btreview eval --check                 # the CI gate: recall & precision must be 1.0
uv run btreview inspect --seed 1             # audit one clean synthetic backtest
uv run btreview inspect --seed 1 --flaws lookahead,nocost   # inject flaws and see them caught
```

## Scope and honesty

- **Not connected to any live or historical trading system** — synthetic backtests only.
- **Four specific, well-defined flaws.** Survivorship bias, data-snooping across many trials, and
  regime overfitting are *not* covered; adding them would need richer inputs.
- **100% on this set means the detectors are correct on clean cases, not that real backtests are easy
  to audit.** The `tiny`/`lookahead` caveat above is the honest edge of what a correlation test can do.
