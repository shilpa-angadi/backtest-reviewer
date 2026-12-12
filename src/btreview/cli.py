"""Command line: review one synthetic backtest, or run the detection eval."""

from __future__ import annotations

import sys

import typer

from btreview.checks import _pearson
from btreview.data import make_backtest
from btreview.evaluate import run_eval
from btreview.gate import check_gate
from btreview.model import FLAWS
from btreview.review import review

app = typer.Typer(add_completion=False, help="Audit a trading backtest for common ways it lies.")


@app.callback()
def main() -> None:
    """Keyless backtest reviewer over labelled synthetic backtests."""


@app.command()
def inspect(seed: int = 1, flaws: str = "") -> None:
    """Build one synthetic backtest (optionally inject flaws) and print the audit."""
    injected = frozenset(f.strip() for f in flaws.split(",") if f.strip())
    bad = injected - set(FLAWS)
    if bad:
        typer.echo(f"unknown flaws: {sorted(bad)}; known: {list(FLAWS)}")
        raise typer.Exit(2)
    bt = make_backtest(seed, injected)
    corr = _pearson([float(s) for s in bt.signals], list(bt.asset_returns))
    typer.echo(f"backtest seed={seed} injected={sorted(injected) or '[]'}")
    typer.echo(
        f"  bars={len(bt.signals)} costs_bps={bt.costs_bps} oos_sharpe={bt.oos_sharpe} signal~return corr={corr:+.3f}"
    )
    findings = review(bt)
    if not findings:
        typer.echo("  no findings — looks clean")
    for f in findings:
        typer.echo(f"  [{f.code}] {f.message}")


@app.command()
def eval(check: bool = False, reps: int = 5) -> None:
    """Score detection over all flaw combinations against known labels."""
    report = run_eval(reps=reps)
    gate = check_gate(report)
    typer.echo(gate.reason)
    if check:
        typer.echo(f"GATE: {'PASS' if gate.passed else 'FAIL'}")
        if not gate.passed:
            sys.exit(1)


if __name__ == "__main__":
    app()
