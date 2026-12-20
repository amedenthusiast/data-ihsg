# RS15 joint retail distribution + active institution accumulation

[Verified successful run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50591888436) — 2026-12-20.

999 sessions (2022-10-18 to 2026-12-18), 907 price-universe stocks, 1,484 technical candidate observations, 456 eligible IHSG sessions. KSEI history 2021-12-30 to 2026-11-30; conservative report month M available in M+2. Both changes must occur during the same month: Local Individual ownership share decreases >=0.05 pp and local Corporate + IB + Securities increases >=0.05 pp. Cumulative changes in both directions >=0.05 × horizon pp. joint3 = >=2/3 months, joint6 = >=4/6, either = either horizon, both = both horizons, strict3/6 = every month. Ranking by concordant-month fraction plus minimum cumulative change per month, RS tiebreaker. Full portfolio simulation retains technical rules, five positions, buy 0.35%/sell 0.45% fees; 0.2% per-side additional slippage tested separately.

## Historical simulations

| Period | Profile | Extra slippage | CAGR % | Max DD % | Win % | Trades | Closed | Open |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| full | RS | 0 | -7.898 | -52.86 | 18.49 | 119 | 119 | 0 |
| full | joint3 | 0 | -4.014 | -25.003 | 18.6 | 43 | 43 | 0 |
| full | joint6 | 0 | -3.91 | -17.299 | 11.76 | 17 | 17 | 0 |
| full | either | 0 | -4.689 | -25.014 | 17.78 | 45 | 45 | 0 |
| full | both | 0 | -3.298 | -15.924 | 13.33 | 15 | 15 | 0 |
| full | strict3 | 0 | -0.813 | -11.545 | 25 | 12 | 12 | 0 |
| full | strict6 | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| full | RS | 0.002 | -9.929 | -56.111 | 18.49 | 119 | 119 | 0 |
| full | joint3 | 0.002 | -4.813 | -25.769 | 18.6 | 43 | 43 | 0 |
| full | joint6 | 0.002 | -4.211 | -17.996 | 11.76 | 17 | 17 | 0 |
| full | either | 0.002 | -5.426 | -25.781 | 17.78 | 45 | 45 | 0 |
| full | both | 0.002 | -3.562 | -16.552 | 13.33 | 15 | 15 | 0 |
| full | strict3 | 0.002 | -1.039 | -11.93 | 25 | 12 | 12 | 0 |
| full | strict6 | 0.002 | 0 | 0 | NA | 0 | 0 | 0 |
| train | RS | 0 | -28.079 | -51.704 | 15.38 | 91 | 91 | 0 |
| train | joint3 | 0 | -0.985 | -17.586 | 22.22 | 27 | 27 | 0 |
| train | joint6 | 0 | -4.512 | -11.817 | 16.67 | 12 | 12 | 0 |
| train | either | 0 | -2.21 | -19.793 | 20.69 | 29 | 29 | 0 |
| train | both | 0 | -3.355 | -10.352 | 20 | 10 | 10 | 0 |
| train | strict3 | 0 | -1.258 | -7.82 | 28.57 | 7 | 7 | 0 |
| train | strict6 | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| test2025 | RS | 0 | 72.752 | -18.515 | 23.53 | 22 | 17 | 5 |
| test2025 | joint3 | 0 | -12.461 | -18.396 | 0 | 15 | 10 | 5 |
| test2025 | joint6 | 0 | -3.077 | -5.476 | 0 | 5 | 3 | 2 |
| test2025 | either | 0 | -12.461 | -18.396 | 0 | 15 | 10 | 5 |
| test2025 | both | 0 | -3.077 | -5.476 | 0 | 5 | 3 | 2 |
| test2025 | strict3 | 0 | 0.452 | -6.117 | 0 | 5 | 3 | 2 |
| test2025 | strict6 | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| test2026 | RS | 0 | 20.926 | -12.639 | 33.33 | 9 | 9 | 0 |
| test2026 | joint3 | 0 | 8.41 | -12.774 | 33.33 | 3 | 3 | 0 |
| test2026 | joint6 | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| test2026 | either | 0 | 8.41 | -12.774 | 33.33 | 3 | 3 | 0 |
| test2026 | both | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| test2026 | strict3 | 0 | 0 | 0 | NA | 0 | 0 | 0 |
| test2026 | strict6 | 0 | 0 | 0 | NA | 0 | 0 | 0 |

## Paired moving-block bootstrap

1,000 simulations each for 63-session primary and 126-session sensitivity block lengths. Same randomly drawn contiguous blocks for all profiles. Resample realized daily portfolio returns and counts of wins/closures together. Reconstruct NAV and drawdown; report 2.5th/50th/97.5th empirical percentiles. These resample realized portfolios, rather than generate new stock paths or re-execute fills. Regime dependence, scarce trades, survivorship bias, corporate-actions and daily bar limitations remain. Win rates calculated on closures only. All-zero strict6 is inactive cash, so win rate undefined.

| Block | Profile | CAGR interval % | Win interval % | DD interval % | CAGR Δ interval pp | Win Δ interval pp | Positive CAGR % | Beat RS on both % |
|---:|---|---|---|---|---|---|---:|---:|
| 63 | RS | -28.04 / -6.37 / 30.16 | 11.21 / 19.66 / 28.21 | -77.55 / -53.03 / -27.56 | 0 / 0 / 0 | 0 / 0 / 0 | 32.5 | 0 |
| 63 | joint3 | -13.2 / -2.57 / 9.44 | 6.45 / 20.83 / 36.36 | -51.35 / -29.62 / -14.06 | -38.23 / 4.12 / 28.45 | -12.47 / 0.83 / 16.96 | 32.9 | 41.7 |
| 63 | joint6 | -7.31 / -3.81 / -0.34 | 0 / 12.5 / 30.77 | -28.7 / -17.98 / -8.67 | -34.03 / 2.54 / 24.18 | -22.1 / -7.02 / 12.34 | 1.7 | 13.6 |
| 63 | either | -13.82 / -3.37 / 8.22 | 6.06 / 20 / 33.9 | -52.31 / -30.64 / -14.34 | -38.5 / 3.57 / 27.35 | -12.81 / -0.24 / 13.67 | 28.9 | 38 |
| 63 | both | -6.24 / -3.18 / 0.13 | 0 / 14.29 / 40 | -25.94 / -15.82 / -7.71 | -33.79 / 3.13 / 25.16 | -21.93 / -5.25 / 20.47 | 3.1 | 18.5 |
| 63 | strict3 | -5.38 / -0.73 / 4.71 | 5.74 / 28.57 / 50 | -24.84 / -13.88 / -6.17 | -32.66 / 6.04 / 27.13 | -11.4 / 8.18 / 33.97 | 39.4 | 55.8 |
| 63 | strict6 | 0 / 0 / 0 | NA | 0 / 0 / 0 | -30.16 / 6.37 / 28.04 | NA | 0 | NA |
| 126 | RS | -29.3 / -6.67 / 38.1 | 12.82 / 20.35 / 28.67 | -79.14 / -55.13 / -28.22 | 0 / 0 / 0 | 0 / 0 / 0 | 33.6 | 0 |
| 126 | joint3 | -11.11 / -2.22 / 8.25 | 7.32 / 21.85 / 36.67 | -46.85 / -27.53 / -14.43 | -47.78 / 4.52 / 31.71 | -13.18 / 1.25 / 17.58 | 32.7 | 46.8 |
| 126 | joint6 | -6.41 / -3.7 / -0.97 | 0 / 13.33 / 28.57 | -26.41 / -17.52 / -9.68 | -40.43 / 3 / 24.72 | -22.86 / -6.71 / 9.35 | 0.4 | 16.3 |
| 126 | either | -11.54 / -2.99 / 7.75 | 6.98 / 20.66 / 33.35 | -48.02 / -28.65 / -15.16 | -47.88 / 3.58 / 30.57 | -13.39 / 0.17 / 14.29 | 26.7 | 41.9 |
| 126 | both | -5.51 / -3.09 / -0.3 | 0 / 15.79 / 37.5 | -23.91 / -15.33 / -8.6 | -40.32 / 3.79 / 26 | -22.86 / -4.76 / 18.72 | 1.8 | 24.5 |
| 126 | strict3 | -3.79 / -0.47 / 2.9 | 9.09 / 30 / 50 | -21.16 / -13 / -7.67 | -40.09 / 6 / 29.06 | -11.11 / 8.96 / 30.54 | 39.2 | 61.7 |
| 126 | strict6 | 0 / 0 / 0 | NA | 0 / 0 / 0 | -38.1 / 6.67 / 29.3 | NA | 0 | NA |

All active variants had negative full-period CAGR. Strict3: 12 trades only; both paired-difference intervals cross zero, and no trades in 2026 independent evaluation. The drawdown improvement partly reflects increased cash exposure. Do not hard-gate production alerts from these results. Include joint 3/6-month confirmation alongside original RS15 and KSEI informational score.
