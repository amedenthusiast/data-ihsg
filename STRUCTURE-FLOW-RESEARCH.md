# Market structure + KSEI exploratory backtest
Research only; live RS15 alerts remain unchanged.

## Data
- Short archive: dashboard OHLCV with KSEI Balance Position monthly ownership.
- Long archive: KSEI month-end ZIPs and Yahoo daily OHLCV, 2015 warm-up; intended evaluation 19 Dec 2016–18 Dec 2026. Actual available dates and symbol match coverage are printed in the workflow. Historical missing/delisted symbols can bias results.
- Ownership percentages from deposited equity shares. Individual retail and 12 separate institutional categories (local/foreign CP, IB, SC, MF, PF, IS), not combined; same category must accumulate over a window.
- Month M used from month M+2, no current-month forward fill, require contiguous 3 or 6 changes. 0.02 pp monthly directional threshold; cumulative minimum 0.10 pp. Retail retracement proxy versus prior 12-month minimum, not a verified Wyckoff phase.
- The script does NOT apply current P/E, PBV, EPS growth, dividend, 1%/5% holdings or number of shareholders as if they had been known historically. Point-in-time publication archives for those inputs still require validation.
- Yahoo OHLC prices are split adjusted; historical ticks and turnover estimates can differ from actual as-traded values. Cash dividends not credited. Corporate actions, suspensions, delistings and historical ticker changes require further validation.

## Strategy
40 combinations: 2 market structures (uptrend retracement and range), 2 entry confirmations (reversal / pivot-based divergence), 5 flow profiles (technical matched control, 2/3 months, 4/6 months, 3/3 strict, retail-retracement proxy), and 2 exits (full TP at outer structural extension, half at lower target then Supertrend ATR(10) x3).
Pivots confirmed five sessions afterward. Structural stop fixed four ticks below known support; no moving window lows. Range requires support and resistance pivot clusters. Trend/market filters use trailing daily data; long-term bearishness approximated by EMA200 and 63/252-session metrics, not discretionary chart labels. Exclude IHSG daily/weekly/monthly losses at 1/5/10%. Minimum median daily turnover IDR 1 billion (interpreted "1M" as one billion rupiah).
Enter next open within 3% of signal close. Risk cap 1% equity per trade, 25% position allocation cap, max six concurrent positions, 100-share lots. Target must offer at least 2R net of fees/slippage before entry. Buy 0.35%, sell 0.45%, plus 0.2% slippage each side. Stop gaps filled at opening, conservative stop-first when both TP and SL touched. 365-calendar-day limit when tradable. End-period positions marked to market; win rate and R:R calculated from closed positions only; realized R:R = mean positive trade R / mean absolute negative trade R. Bootstrap resamples 21-session blocks of realized portfolio P&L and closure-associated R's; not fresh OHLC simulations.

## Validation
Select top six profiles on chronological development only; holdout not used to rank. 100 paired block resamples of holdout. Report median and 5th/95th percentiles and number of paths jointly meeting CAGR >=10%, win rate >30%, R:R >=2. Development eligibility additionally requires 20 closed trades and mean holding <=90 calendar days. Holdout performance is not guaranteed future performance. No live deployment until validated.

## Stage 1 actual results (2026-12-20)
[Successful GitHub run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50623314999). KSEI 142/143 months (June 2017 absent in probe), 1,044 observed ticker codes; 1,040 eligible for price download, 905 had ≥253 valid bars. Missing prices for 135 symbols may cause survivorship bias. IHSG warm-up 2015-01-02; evaluation 2016-12-19 to 2026-12-18, 2,413 sessions; 1,561 technical candidates in matched three-month flow sample. No training profile passed all targets. Top six selected without holdout outcomes:

|Profile|Full CAGR %|Full WR %|Full realized R:R|Full max DD %|Closed trades|Mean/median days|Holdout CAGR %|Holdout WR %|Holdout R:R|100 simulations meeting all targets|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|up / divergence / none / half_st|0.02|27.27|2.82|-14.02|44|48.5/18|1.09|26.32|3.88|1|
|up / reversal / loose6 / half_st|-0.78|22|2.91|-17.87|50|55.4/14|-0.36|17.86|4.42|0|
|up / reversal / strict3 / fixed|-1.68|20|2.69|-23.73|65|33.5/15|-1.61|21.05|2.99|0|
|range / reversal / loose3 / fixed|-2.49|12.77|2.56|-25.68|47|17.7/7|-3.12|12.5|2.61|0|
|range / reversal / none / half_st|-2.8|14.29|3.16|-35.25|70|25.3/12|-3.82|8.82|5.02|0|
|up / divergence / none / fixed|-1.29|23.53|2.65|-26.45|85|39.1/19|1.15|32.43|2.53|0|

### All 40 train profiles

|Profile|CAGR %|WR %|R:R|Max DD %|Closed|Mean days|
|---|---:|---:|---:|---:|---:|---:|
|up / reversal / none / fixed|-8.15|20|2.6|-44.37|185|36|
|up / reversal / none / half_st|-4.95|21.88|2.08|-30.61|96|46.2|
|up / reversal / loose3 / fixed|-5.15|17.28|2.57|-30.11|81|35.4|
|up / reversal / loose3 / half_st|-2.81|19.51|1.91|-18.58|41|43.7|
|up / reversal / loose6 / fixed|-3.57|12.5|2.38|-21.59|40|46.1|
|up / reversal / loose6 / half_st|-1|27.27|1.66|-11.63|22|61.8|
|up / reversal / strict3 / fixed|-1.95|15.38|2.61|-13.99|26|21.5|
|up / reversal / strict3 / half_st|-1.08|15.38|2.2|-9.86|13|30|
|up / reversal / retrace3 / fixed|-4.23|5.71|3.44|-24.42|35|16.6|
|up / reversal / retrace3 / half_st|-1.9|10.53|2.68|-13.45|19|21.7|
|up / divergence / none / fixed|-2.74|17.02|2.8|-19.44|47|35.1|
|up / divergence / none / half_st|-0.68|28|1.99|-9.3|25|47|
|up / divergence / loose3 / fixed|-1.1|14.29|2.4|-7|14|44.9|
|up / divergence / loose3 / half_st|-0.8|12.5|1.44|-4.71|8|67.5|
|up / divergence / loose6 / fixed|-0.24|25|2.26|-3.45|8|36.4|
|up / divergence / loose6 / half_st|-0.27|25|1.3|-2.29|4|31.8|
|up / divergence / strict3 / fixed|-0.12|25|2.56|-3.04|8|65|
|up / divergence / strict3 / half_st|-0.48|16.67|1.52|-3.48|6|84|
|up / divergence / retrace3 / fixed|-0.69|0|NA|-4.08|5|103|
|up / divergence / retrace3 / half_st|-0.52|0|NA|-3.1|4|125|
|range / reversal / none / fixed|-6.15|13.92|2.83|-32.8|79|28.2|
|range / reversal / none / half_st|-2.15|19.44|2.36|-17.84|36|26|
|range / reversal / loose3 / fixed|-2.08|13.04|2.52|-11.92|23|23|
|range / reversal / loose3 / half_st|-0.19|25|1.91|-2.54|4|18.5|
|range / reversal / loose6 / fixed|-1.65|7.69|2.21|-9.54|13|16|
|range / reversal / loose6 / half_st|-0.33|0|NA|-1.99|2|13.5|
|range / reversal / strict3 / fixed|-0.54|14.29|2.89|-6.15|7|26|
|range / reversal / strict3 / half_st|0.31|100|NA|-0.57|1|59|
|range / reversal / retrace3 / fixed|-0.87|11.11|2.89|-5.13|9|18.3|
|range / reversal / retrace3 / half_st|0.14|50|1.91|-1.56|2|31.5|
|range / divergence / none / fixed|-6.25|7.41|2.77|-32.37|54|22.3|
|range / divergence / none / half_st|-3.9|6.25|2.81|-21.39|32|23.6|
|range / divergence / loose3 / fixed|-1.98|5.88|4.41|-15.17|17|18.5|
|range / divergence / loose3 / half_st|-0.23|16.67|3.97|-5.26|6|27.3|
|range / divergence / loose6 / fixed|-1.32|0|NA|-7.92|8|15.9|
|range / divergence / loose6 / half_st|-0.33|0|NA|-2.21|2|8.5|
|range / divergence / strict3 / fixed|-0.34|14.29|4.41|-4.89|7|16.4|
|range / divergence / strict3 / half_st|0.43|50|3.97|-1.27|2|42|
|range / divergence / retrace3 / fixed|-1|0|NA|-7.21|6|36.7|
|range / divergence / retrace3 / half_st|-0.33|0|NA|-3.4|2|31.5|

Stage 2 is exploratory after reviewing Stage 1 and therefore does not have an untouched holdout. It explores confirmed support retests and resistance-to-support breakout retests with flow ranking vs filtering, 2R, 3R and half + Supertrend exits. [Stage 2 run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50623836877).
