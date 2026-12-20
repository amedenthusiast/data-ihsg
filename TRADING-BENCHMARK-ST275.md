# Trading research benchmark — ST 2.75 v1.0 (20 December 2026)

> **Current benchmark update (20 December 2026):** Owner selected Candidate A, ST 2.75 + 63-session return <40% and no maximum impulse, as [SFS-275 v1.1](TRADING-BENCHMARK-SFS275-V1.1.md). Earlier versions and historical results below remain preserved; no live trading changes.


Status: **owner-selected, frozen research benchmark**. Profile `st275` from the original robustness run, not a new optimized strategy. ST 2.5 (`st_938`), ST 5.23%-median reference and fixed-TP reference remain preserved as historical controls. This designation supersedes the benchmark designation in the earlier research freeze protocol, but does not modify any historical results, live RS15 alerts, portfolio monitoring, or email code.

## Exact tested configuration
Source: [immutable backtest code](https://github.com/amedenthusiast/data-ihsg/blob/9a8cbd5aec00b19fc72b609e79722e55df551c2c/scripts/uptrend_st_robustness_1000.py), profile `["st275","either",0.5,true,"st275","pace","markdown_veto",1,1]`. Market data daily OHLCV, KSEI monthly ownership.
- Universe: 4-character stock code with matching KSEI history, at least 253 daily bars, transaction volume positive, close >= Rp50 and median 20-session close × volume >= Rp1bn; 100-share lots, minimum order 200 shares.
- Trend: 252-session price return >8%, EMA50 > EMA200, EMA200 63-session growth >1%, price >=82% EMA200; 63-session stock return <60%, ATR(10)/close <12%. Avoid accelerated moves: reject 21-session return >40% OR >25% and >2× max(2.5%, preceding 63-session geometric per-21-session pace). No cap of 150% on annual return.
- Confirm daily swing pivots five sessions after swing (11-bar window); use confirmed pivots within 180 sessions; latest impulse low L at least 99% of preceding low, impulse high H subsequent, positive width H−L of 10–80% of L. Close within 50–78.6% retracement of impulse.
- RSI(14) Wilder-style EWM: regular bullish divergence (second confirmed low strictly lower, RSI strictly > first +2 points) OR hidden bullish divergence (second low strictly higher, RSI strictly < first −2 points). Latest pivot confirmation within 20 sessions.
- Pullback volume: mean of daily V/MA50 from day after actual impulse high to day before signal <1; at least three observations. Signal-session expansion allowed. Not a full Wyckoff classifier.
- KSEI `net3`: four contiguous monthly observations (three changes), local Individual ownership share falls cumulatively >=0.10 percentage points and at least one separate institutional category rises cumulatively >=0.10 pp. Test local/foreign CP, IB, SC, MF, PF, IS separately, not lumped; institution category need not rise every month. Month M available from M+2 only. Score used to rank qualifying stocks: capped net retail drop and largest institutional increase (each capped 5 pp and divided by 5); ties favor smaller relative stop distance. This is net ownership, not direct broker transaction flow, not proof of coordinated accumulation. No shareholder-count filter, 1%/5% ownership, verified retail retracement 50%, fundamental, stock-IHSG correlation or RS15 filter in this tested variant.
- IHSG: confirmed 10-session pivots (21-bar window); require at least two lows and highs. Reject close <99% of latest confirmed pivot low, or both newer low and high <99% of preceding respective pivots. Reject 5-session return <=−5% or 21-session <=−10%. Daily −1% shock veto is deliberately absent in this specific tested variant. Sideways/non-markdown or uptrend allowed; no discrete proven Wyckoff phase label.
- Entry: next tradable session opening price within ±3% of signal close (backtest attempts next session only); fixed initial structural stop four IDX ticks below impulse low L. Raw entry-to-stop distance 1.5–12% of entry; Fibonacci extension H+0.618×(H−L) must offer >=2R net of costs. This is projected potential, not a take-profit order.
- Position sizing: 1% account equity risk per trade inclusive of modeled costs, max allocation 25% of equity per position, max six concurrent positions, available cash cap, no leverage. Buys 0.35%, sells 0.45%, plus 0.2% slippage each side.
- Exit: full position, no fixed TP or partial TP. Activate Supertrend ATR(10), multiplier 2.75, once intraday high reaches net +1R. After activation, bullish Supertrend stop is max(previous stop, min(Supertrend band, close)), effective next session; bearish flip triggers next tradable opening exit. Initial stop remains until updated. On daily-bar ambiguity, stop first; gap-through stop uses opening price. Max holding 365 calendar days, exit on tradable opening; terminal open trades marked to market.

## Frozen historical results
[Robustness report](UPTREND-ST-ROBUSTNESS-1000.md) · [GitHub Actions completed run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50635000384). 905 matched tickers, 142/143 KSEI months, 2,413 sessions, 19 Dec 2016–18 Dec 2026.
|Measure|Development through 2022|Historical holdout 2023–2026|Full 10 years|
|---|---:|---:|---:|
|CAGR|0.73%|12.26%|5.14%|
|Win rate|33.78%|35.59%|34.59%|
|Realized reward/risk|2.23|4.60|3.33|
|Max drawdown|−16.22%|−20.70%|−20.69%|
|Closed trades|74|59|133|
|Mean holding (calendar days)|36.2|30.6|33.7|
|Median holding (days)|24|22|22|

1,000 paired block-bootstrap paths of historical holdout per block length (not independent simulated stock prices):
|Trading-session block|CAGR p5/median/p95|Median WR|Median R:R (risk:reward)|All three targets|
|---|---|---:|---:|---:|
|21|−1.42/11.50/31.95%|35.92%|1:4.39|460/1000|
|63|−1.39/12.47/34.41%|36.73%|1:4.37|515/1000|
|126|−1.40/16.04/39.61%|38.46%|1:4.54|642/1000|

## Performance yardsticks and prospective evaluation
Long-term market context supplied by owner ([secondary IHSG historical series](https://www.simianx.ai/id/stories/ihsg-jakarta-composite-returns-by-year-every-year-1991-2026-table)): 1991–2025 9.0%, 2006–2025 10.6%, 2016–2025 6.5%, 2021–2025 7.7% nominal IDR price CAGR. Context bands: <7% weak relative to the long-term reference; 7% to <9% intermediate; 9–12% historical target range; >12% to 15% strong; >15% exceptional. Not universal market-regime labels or guaranteed returns. These periods do not directly match the backtest; use identical start/end dates for performance comparisons against IHSG price return, report total return comparison separately if dividend data exist. Do not compare earnings from a resampled holdout against historical index CAGR as evidence of alpha.
Primary absolute hurdle: CAGR >=10%, WR >30%, realized R:R >=1:2. Additional relative evaluation: net portfolio CAGR versus same-period IHSG, maximum drawdown, trading frequency and holding duration (mean <=90 days). Report CAGR delta in percentage points, both drawdowns and sample size, not just absolute target. Benchmark chosen because of owner's preference; results do not prove absence of overfitting: past holdout repeatedly inspected, 2.75 training CAGR lower than 2.5, worse DD, paired 95% CAGR delta −2.71 to +18.93 pp crosses zero. Historical walk-forward comparison was frozen ST2.5 vs adaptive, not a fresh independent ST2.75 test.
Freeze 20 Dec 2026. Prospective data begins next actual trading session; research evaluation not yet operational. Require >=12 months AND >=30 closed trades before reassessing, without parameter changes on prospective data. If subsequent variants are tested, retain this unmodified benchmark. Historical archive missing June 2017 and 135 ticker price histories; possible survivorship/corporate action bias; dividends excluded and estimated costs. No claim of guaranteed returns or live deployment.
