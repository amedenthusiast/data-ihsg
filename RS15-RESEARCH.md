# RS15 multi-month KSEI research — 20 December 2026

[Successful Actions run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50590624046).
999 sessions from 2022-10-18 to 2026-12-18; 907 current-universe tickers, 1,484 candidate observations, 456 market-eligible sessions. KSEI archive coverage 2021-12-30 to 2026-11-30 with 1,014 tickers; all scored signal observations covered. Month M eligible from first day of M+2 because historical publication dates are not available. Three or six consecutive monthly changes, each threshold 0.05 pp. Rank uses flow first, RS second; positive-only variants are research, never live gates.

CAGR and drawdown are percentages; win rate uses only closed positions, independent periods start from cash and mark open positions to market. Full period and individual years are not additive. Prior backtest lacking the risk-off exit is not comparable. A single price snapshot universe may omit delisted securities, and fills based on daily OHLC are idealized. No dividends or market impact; transaction fees 0.35% / 0.45%, 0.2% additional slippage sensitivity for two variants.

| Period | Profile | Mode | Slippage | CAGR % | Max DD % | Win % | Trades | Closed | Open | Risk exits |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full | RS | rank | 0 | -7.898 | -52.86 | 18.49 | 119 | 119 | 0 | 25 |
| full | equal3 | rank | 0 | -2.827 | -48.558 | 18.42 | 114 | 114 | 0 | 27 |
| full | retail3 | rank | 0 | -0.669 | -46.624 | 20.35 | 113 | 113 | 0 | 26 |
| full | retail6 | rank | 0 | 0.586 | -43.61 | 18.52 | 108 | 108 | 0 | 25 |
| full | consistent3 | rank | 0 | -2.75 | -45.688 | 21.05 | 114 | 114 | 0 | 27 |
| full | consistent6 | rank | 0 | 0.671 | -43.611 | 19.44 | 108 | 108 | 0 | 25 |
| full | active3 | rank | 0 | 1.57 | -45.67 | 21.82 | 110 | 110 | 0 | 26 |
| full | retail3 | positive | 0 | -2.756 | -39.586 | 19 | 100 | 100 | 0 | 21 |
| full | consistent3 | positive | 0 | -5.031 | -42.031 | 17.89 | 95 | 95 | 0 | 21 |
| full | consistent6 | positive | 0 | 0.904 | -37.18 | 17.44 | 86 | 86 | 0 | 21 |
| full | RS | rank | 0.002 | -9.929 | -56.111 | 18.49 | 119 | 119 | 0 | 25 |
| full | consistent3 | rank | 0.002 | -4.575 | -48.293 | 21.05 | 114 | 114 | 0 | 27 |
| train | RS | rank | 0 | -28.079 | -51.704 | 15.38 | 91 | 91 | 0 | 19 |
| train | equal3 | rank | 0 | -20.649 | -48.558 | 15.73 | 89 | 89 | 0 | 20 |
| train | retail3 | rank | 0 | -17.268 | -46.624 | 18.18 | 88 | 88 | 0 | 19 |
| train | retail6 | rank | 0 | -17.54 | -43.61 | 15.66 | 83 | 83 | 0 | 19 |
| train | consistent3 | rank | 0 | -16.68 | -45.688 | 18.6 | 86 | 86 | 0 | 19 |
| train | consistent6 | rank | 0 | -17.532 | -43.611 | 16.87 | 83 | 83 | 0 | 19 |
| train | active3 | rank | 0 | -16.667 | -45.67 | 18.6 | 86 | 86 | 0 | 19 |
| train | retail3 | positive | 0 | -14.654 | -39.586 | 17.81 | 73 | 73 | 0 | 14 |
| train | consistent3 | positive | 0 | -17.966 | -42.031 | 16.18 | 68 | 68 | 0 | 14 |
| train | consistent6 | positive | 0 | -16.841 | -37.18 | 12.31 | 65 | 65 | 0 | 15 |
| test2025 | RS | rank | 0 | 72.752 | -18.515 | 23.53 | 22 | 17 | 5 | 2 |
| test2025 | equal3 | rank | 0 | 65.665 | -18.934 | 20 | 20 | 15 | 5 | 2 |
| test2025 | retail3 | rank | 0 | 65.665 | -18.934 | 20 | 20 | 15 | 5 | 2 |
| test2025 | retail6 | rank | 0 | 53.62 | -20.442 | 20 | 20 | 15 | 5 | 2 |
| test2025 | consistent3 | rank | 0 | 46.04 | -21.129 | 22.22 | 23 | 18 | 5 | 2 |
| test2025 | consistent6 | rank | 0 | 53.62 | -20.442 | 20 | 20 | 15 | 5 | 2 |
| test2025 | active3 | rank | 0 | 76.575 | -14.102 | 28.57 | 19 | 14 | 5 | 2 |
| test2025 | retail3 | positive | 0 | 36.198 | -22.373 | 11.76 | 22 | 17 | 5 | 2 |
| test2025 | consistent3 | positive | 0 | 33.221 | -22.819 | 11.76 | 22 | 17 | 5 | 2 |
| test2025 | consistent6 | positive | 0 | 51.474 | -21.04 | 15.38 | 18 | 13 | 5 | 2 |
| test2026 | RS | rank | 0 | 20.926 | -12.639 | 33.33 | 9 | 9 | 0 | 4 |
| test2026 | equal3 | rank | 0 | 1.731 | -17.242 | 20 | 10 | 10 | 0 | 4 |
| test2026 | retail3 | rank | 0 | 1.731 | -17.242 | 20 | 10 | 10 | 0 | 4 |
| test2026 | retail6 | rank | 0 | 0.658 | -17.256 | 18.18 | 11 | 11 | 0 | 4 |
| test2026 | consistent3 | rank | 0 | 0.658 | -17.256 | 18.18 | 11 | 11 | 0 | 4 |
| test2026 | consistent6 | rank | 0 | 0.815 | -17.132 | 18.18 | 11 | 11 | 0 | 4 |
| test2026 | active3 | rank | 0 | 0.658 | -17.256 | 18.18 | 11 | 11 | 0 | 4 |
| test2026 | retail3 | positive | 0 | -1.807 | -21.007 | 20 | 10 | 10 | 0 | 3 |
| test2026 | consistent3 | positive | 0 | -0.839 | -19.582 | 18.18 | 11 | 11 | 0 | 4 |
| test2026 | consistent6 | positive | 0 | 1.001 | -17.823 | 18.18 | 11 | 11 | 0 | 3 |

Active3 has highest full-period CAGR and win rate among tested profiles, but underperforms RS alone in 2026. No rank or filter improves both outcomes consistently across calibration and both evaluations. Default score consistent3 reflects requested retail/active/passive/foreign weighting (4/3/1/1), presented in alerts only; no extra exclusion filter. Do not interpret the score as an experimentally proven edge.
