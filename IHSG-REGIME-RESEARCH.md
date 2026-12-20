# IHSG market-regime and stock correlation research
Stage 3, exploratory (prior historical results were already seen). Live RS15 unchanged.
[Run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50629036429)

## Correlation
Pearson correlation of daily log price returns, aligned to IHSG sessions, with no forward filling. 63 sessions (minimum 55 observations) and 126 sessions (minimum 110 observations). Both must exceed threshold 0.30, 0.50, or 0.70; comparator no correlation filter. Screen ranks by minimum of the two correlations, using 20-day median turnover >= IDR 1 billion. Correlation is not beta or directional forecasting, and does not imply diversification. Stock OHLC split-adjusted as prior archive; dividends not credited.

## Regime
IHSG pivots confirmed after 10 sessions on both sides. A lower confirmed low >1% or break below latest confirmed swing low >1%, or lower high with materially declining EMA200, vetoes strict entries. Bull pullback requires higher high, stable/higher low, non-declining EMA200, and 23.6–78.6% retracement of preceding confirmed upswing. Sideways accumulation proxy requires clustered last two lows and highs, non-declining/stable long-term structure and close within the range. Sideways is not proof of institutional accumulation. Other states (extension, unclear) do not qualify. Prior daily/weekly/monthly shock gate remains in both controls.

## Stock setup and evaluation
Confirmed stock pivots (five sessions to confirm), uptrend fib retracement 38.2–78.6%, range entry bottom 23.6% of pivot-defined range; four ticks below structural low, net entry reward/risk >=2. Both stand-alone and combined setups. Reversal or divergence. KSEI matched three-month control, 2/3 accumulation, strict 3/3. Fixed exit or partial + Supertrend. 288 combinations. 6 predefined paired ablations (same stock setup/flow/exit), plus up to six selected strict-market and correlated profiles ranked by 2016–2022 research performance. 2023–2026 evaluation and 100 paired 21-session block bootstrap paths. Prior holdout has been viewed, so this is not fresh out-of-sample validation. Same risk, trading costs, coverage limitations as STRUCTURE-FLOW-RESEARCH.md. No live deployment.

## Completed price-only results (18 Dec 2026)
230 liquid tickers had valid correlation both windows; 133 >=0.50 and 35 >=0.70 in both. Ranked by min(63,126).

|Ticker|63 sessions|126 sessions|Median turnover IDR|
|---|---:|---:|---:|
|BMRI|0.8758|0.8342|443160543500|
|BBRI|0.8849|0.8323|532901689000|
|HRUM|0.8745|0.8132|3188072250|
|ASSA|0.8659|0.8104|2842576200|
|BBTN|0.8667|0.8039|10306159500|
|BUMI|0.8442|0.8031|255353984200|
|BBNI|0.8538|0.7975|106522188500|
|EMTK|0.8162|0.7972|13666612100|
|NISP|0.8419|0.7785|2575373000|
|BBCA|0.8195|0.7755|850135652500|
|ANTM|0.8358|0.7657|113244438000|
|TLKM|0.8547|0.7637|285094542000|
|AMMN|0.8045|0.7602|140453102500|
|CBDK|0.7837|0.7449|1856262000|
|BSDE|0.8303|0.7431|4837345500|
|DEWA|0.7547|0.7404|178638864600|
|NICL|0.7403|0.7555|3591702400|
|BJTM|0.7961|0.7373|1799095300|
|BBYB|0.8026|0.7372|3929531050|
|ADMR|0.7964|0.7315|32692353000|
|NCKL|0.7564|0.7284|18491501000|
|HUMI|0.7841|0.7264|1080858550|
|PANI|0.722|0.7379|13064836500|
|BKSL|0.7293|0.7117|1973134000|
|ASII|0.7696|0.7077|180374026250|
|TINS|0.7735|0.7061|95882052000|
|INDY|0.8146|0.7055|25907915000|
|GJTL|0.867|0.7049|1837592750|
|INET|0.7661|0.7044|17071090400|
|SMSM|0.8333|0.7037|2201750500|

Regimes: 1,061 markdown, 413 unclear, 392 bull extension, 382 sideways proxy, 165 bull pullback (2,413 sessions total). 547/2,413 (22.67%) pass the structural gate before prior market shock filters. 18 Dec: markdown; latest confirmed low 4824.36 vs 4907.37, latest high 5493.83 vs 6712.50. Dashboard snapshot close approximately 5191.50. No strict entry on the latest session.

## Data coverage quality gate
The first run technically succeeded but recovered just 99 KSEI months rather than 142 in prior Stage 1/2. Its backtest/bootstraps are **not comparable and must not be used**: 2023–2025 archive retrieval lost many months, eliminating valid opportunities by construction. Price correlation and regime results are independent of those gaps. A new attempt with exact previously verified release dates and fallback host has started: https://github.com/amedenthusiast/data-ihsg/actions/runs/50629498551. Coverage guard requires >=138 months and contiguous 2023–2025 prior to simulation. No claim of CAGR improvement until a complete dataset and results are verified.

## Validated rerun completed (20 December 2026)
[Successful workflow](https://github.com/amedenthusiast/data-ihsg/actions/runs/50629498551). 142/143 calendar months of KSEI ownership data; only Jun 2017 absent. 905/1040 ticker candidates with adequate prices. 2,413 trading sessions from 2016-12-19 to 2026-12-18, 3,679 candidate observations. All 288 development profiles failed combined criteria. This supersedes the incomplete archive run; price and market regime classification unchanged. 100 paired bootstrap paths per selected profile, resampled from 2023–2026 holdout with 21-session blocks. Zero paths achieved CAGR >=10%, WR >30%, and RR >=2 among the 12 tested profiles. Where no trades occur, 0% CAGR is idle cash and WR/RR undefined, not evidence of profitability.

|Profile|10y CAGR %|WR %|Realized RR|10y closed trades|Max DD %|Holdout CAGR %|Bootstrap CAGR p5/median/p95 %|100 paths passing all targets|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|both / reversal / loose3 / half_st / none / base|-2.63|21.65|2.37|97|-33.78|-1.86|-7.36 / -2.08 / 2.85|0|
|both / reversal / loose3 / half_st / none / strict|-0.67|19.23|2.89|26|-16.8|-0.58|-2.35 / -0.74 / 1.41|0|
|both / reversal / loose3 / half_st / c30 / base|-1.03|25.64|1.87|39|-13.92|-0.63|-2.88 / -0.64 / 1.6|0|
|both / reversal / loose3 / half_st / c30 / strict|0.13|30|2.84|10|-7.04|0|0 / 0 / 0|0|
|both / reversal / loose3 / half_st / c50 / base|-0.52|18.18|1.76|11|-6.99|-0.44|-1.04 / -0.44 / 0|0|
|both / reversal / loose3 / half_st / c50 / strict|-0.2|0|NA|2|-2.74|0|0 / 0 / 0|0|
|both / reversal / none / fixed / c30 / strict|-0.99|25|2.27|52|-13.2|-1.4|-2.88 / -1.37 / 0.03|0|
|both / reversal / none / half_st / c30 / strict|-0.53|20|2.97|25|-13.84|-0.19|-0.56 / -0.19 / 0|0|
|up / reversal / none / fixed / c30 / strict|-0.82|25|2.18|36|-12.58|-0.71|-1.93 / -0.56 / 0.32|0|
|both / reversal / none / fixed / c50 / strict|0.43|44.44|2.4|9|-4.68|-0.25|-0.87 / -0.14 / 0.25|0|
|range / reversal / none / fixed / c50 / strict|0.44|66.67|2.78|3|-2.68|0|0 / 0 / 0|0|
|range / reversal / none / half_st / c50 / strict|0.39|100|NA|1|-1.19|0|0 / 0 / 0|0|

No strategy promoted to live. The strict filter substantially reduces both exposure and trade frequency. Previous holdout already observed during earlier studies, so this remains exploratory, not independent prospective validation.
