# IHSG market-regime and stock correlation research
Stage 3, exploratory (prior historical results were already seen). Live RS15 unchanged.
[Run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50629036429)

## Correlation
Pearson correlation of daily log price returns, aligned to IHSG sessions, with no forward filling. 63 sessions (minimum 55 observations) and 126 sessions (minimum 110 observations). Both must exceed threshold 0.30, 0.50, or 0.70; comparator no correlation filter. Screen ranks by minimum of the two correlations, using 20-day median turnover >= IDR 1 billion. Correlation is not beta or directional forecasting, and does not imply diversification. Stock OHLC split-adjusted as prior archive; dividends not credited.

## Regime
IHSG pivots confirmed after 10 sessions on both sides. A lower confirmed low >1% or break below latest confirmed swing low >1%, or lower high with materially declining EMA200, vetoes strict entries. Bull pullback requires higher high, stable/higher low, non-declining EMA200, and 23.6–78.6% retracement of preceding confirmed upswing. Sideways accumulation proxy requires clustered last two lows and highs, non-declining/stable long-term structure and close within the range. Sideways is not proof of institutional accumulation. Other states (extension, unclear) do not qualify. Prior daily/weekly/monthly shock gate remains in both controls.

## Stock setup and evaluation
Confirmed stock pivots (five sessions to confirm), uptrend fib retracement 38.2–78.6%, range entry bottom 23.6% of pivot-defined range; four ticks below structural low, net entry reward/risk >=2. Both stand-alone and combined setups. Reversal or divergence. KSEI matched three-month control, 2/3 accumulation, strict 3/3. Fixed exit or partial + Supertrend. 288 combinations. 6 predefined paired ablations (same stock setup/flow/exit), plus up to six selected strict-market and correlated profiles ranked by 2016–2022 research performance. 2023–2026 evaluation and 100 paired 21-session block bootstrap paths. Prior holdout has been viewed, so this is not fresh out-of-sample validation. Same risk, trading costs, coverage limitations as STRUCTURE-FLOW-RESEARCH.md. No live deployment.
