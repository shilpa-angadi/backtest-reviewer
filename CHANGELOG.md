# Changelog

2026-12-12 | initial build | keyless backtest reviewer: detects lookahead (significance test on signal vs same-bar return, |t|>6, abstains <30 bars), nocost (0 bps w/ turnover>0), nooos (no OOS Sharpe), tiny (<20 trades). Measured on 60 labelled synthetic backtests: recall 1.000, precision 1.000, exact-match 1.000.
2026-12-12 | checks.py/evaluate.py | lookahead moved from raw corr>0.25 to a t-significance test + 30-bar precondition | first eval had precision 0.941 (10 false alarms): corr test tripped on 15-bar tiny backtests where leak and noise overlap (measured clean |t|<=4.2 vs leak>=2.8 at n=15). tiny+lookahead combos excluded from eval (cannot assess look-ahead on too-small sample).
