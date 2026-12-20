# ST275 v1.1 — multi-setup portfolio and 3:1 research
Research only; frozen [SFS275 v1.1](TRADING-BENCHMARK-SFS275-V1.1.md) and live trading bot unchanged. Same data 905 matched tickers 2413 sessions 2016-12-19 to 2026-12-18, 142/143 KSEI months. Benchmark standalone A exactly reproduced (5.75% CAGR, 36.13% WR, 3.47 RR, DD −18.55%, 119 closed trades, holdout 14.17%). Observed daily mean invested NAV 14.13%, mean positions 1.175.
## Setup definitions
- A: exact frozen benchmark; Fib 50–78.6%, RSI regular OR hidden bullish divergence, net3 KSEI, strict uptrend, volume pullback ratio<1, conservative anti-parabolic, 63d <40%, structural stop four ticks, full-position ST275 activates +1R.
- B: same uptrend and flow filters, Fib 23.6–<50%, actual confirmed higher pivot low formed after impulse high, four ticks below that low, RSI divergence/volume and projected outer extension 2R; same trailing exit. 
- C breakout/retest: 2 confirmed support and resistance touches, range width 10–50% of low, duration >=40 sessions, last 120 sessions, respective cluster proximity 3%, >=10 sessions between same-type touches; breakout close >1% above resistance with V/MA50>1, freeze range, within 20 sessions confirmed post-breakout pivot low within ±3% former resistance, close former resistance to +5%, green candle and volume below breakout volume; four ticks below retest low, target projected one range width above resistance, same ST275 trailing. 
- D range support entry: same range, Fib 80–94% (around 87.5%), regular OR hidden bullish RSI divergence within 20 confirmed sessions, stop 4 ticks below range low; target 12.5% retracement (midpoint of 0–25% interval), projected net >=2R on actual opening; full target exit OR activated ST275 trail at net +1R, stop-first ambiguity. No fixed target for A/B/C. C/D use same net3, IHSG non-markdown and weekly/monthly filters, liquidity price universe, anti-parabolic, 63d<40%, ATR<12%, price>=82% EMA200; early mild bearish exclusion (252d>=−10%, EMA200 slope>−3.5%) rather than strict A/B annual uptrend. User did not specify exact pivot-cluster thresholds or midpoint TP; research assumptions. 
- Original range definition produces zero C/D signals (A 552, B 272 signal observations). As explicit follow-up after zero-signal observation, alternate range uses past 180 sessions, >=2 confirmed same-type pivot hits within 5% and >=10 sessions apart, width 8–65%, duration >=30 sessions, latest cluster hits no older than 65 sessions, pivot extremes inside tolerance +/-5% since pair formation. Select most recent balanced cluster, then touch count. All remaining parameters unchanged. This is exploratory, not independently validated; a zero-signal variant is inconclusive. Alternate diagnostic: 62,336 common observations, 36,379 ranges, 3,875 D-zone, 585 D-divergence, 572 D signal; 493 C breakout, 4,495 C pending, 75 retest, 72 C signal. Repeated ticker/day candidate observations are not unique trades. 
## Portfolio sizing and testing
One cash account, no duplicate symbols, max6 positions, 25% allocation cap, next-open ±3% and stop distance 1.5–12%, entry projected net >=2R, exact same fee/slippage and 365 day cap. Equal: 1% initial risk all, flow score priority. Priority: A first (3:1 ordinal rank), 1% risk all. Relative: A first, A1%, others 0.333%. Scaled: A first, A3%, others1%, aggregate conservative initial-risk cap 6% of equity (not a guarantee against gaps), same 25% allocation cap; actual risk not always 3x due caps. A_scaled alone isolates risk increase from strategy diversification. 1,000 paired bootstrap paths per 21/63/126-session block for both full and historical holdout; neither independent future data nor guarantees. 
## Alternate range full results (primary informative test)
[Completed run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50645395414) · [code](scripts/st275_multisetup_range2.py)
|Profile|Development CAGR %|Full CAGR %|Holdout CAGR %|WR %|RR|DD %|Closed trades|Mean holding days|Mean exposure %|Closed by sleeve|Full median bootstrap CAGR 21/63/126 %|Holdout median bootstrap CAGR 21/63/126 %|Full joint pass /1000 (21)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|
|A|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|14.13|A:119|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|
|A_scaled|3.07|13|30|36.28|3.66|-29.54|113|36.7|24.46|A:113|13.01 / 13.21 / 11.66|29.2 / 30.7 / 38.64|574|
|B|-2.67|-1.32|0.73|27.27|1.81|-20.99|55|31.7|6.84|B:55|-1.32 / -1.14 / -0.98|0.8 / 0.94 / 1.9|0|
|C|-0.37|-0.63|-1.03|20|2.08|-12.95|20|28.2|3.24|C:20|-0.59 / -0.68 / -0.7|-1.05 / -1.06 / -1.03|0|
|D|-4.12|-3.89|-3.56|29.23|1.32|-32.88|130|19.8|11.09|D:130|-3.78 / -3.74 / -3.71|-3.49 / -3.43 / -3.52|0|
|AB_equal|-2.06|4.47|15.3|32.69|3.24|-27.19|156|34.3|18.97|B:47, A:109|4.37 / 4.81 / 4.08|15.07 / 16.14 / 20.15|121|
|AB_priority|-1.85|4.6|15.3|33.33|3.18|-27.19|156|34.3|18.92|B:46, A:110|4.51 / 4.96 / 4.22|15.07 / 16.14 / 20.15|128|
|AB_relative|-0.06|5.68|15.1|33.33|3.18|-20.16|156|34.3|15.32|B:46, A:110|5.53 / 5.89 / 5.05|14.66 / 15.55 / 19.11|165|
|AB_scaled|1.76|12.22|30.24|32.45|3.33|-32.74|151|34.2|27.15|B:42, A:109|12.18 / 12.88 / 11.22|30.02 / 31.68 / 39.63|456|
|ABC_equal|-1.98|4.12|14.14|31.98|3.12|-32.84|172|33.9|21.72|B:45, A:109, C:18|4.01 / 4.41 / 3.78|13.92 / 14.93 / 18.73|102|
|ABC_priority|-1.77|4.27|14.14|32.56|3.07|-32.89|172|33.9|21.68|B:44, A:110, C:18|4.23 / 4.58 / 3.86|13.92 / 14.93 / 18.73|110|
|ABC_relative|-0.07|5.53|14.66|32.56|3.07|-20.63|172|33.9|16.22|B:44, A:110, C:18|5.41 / 5.73 / 4.82|14.1 / 15.02 / 18.66|152|
|ABC_scaled|1.01|11.14|28.51|31.93|3.23|-34.35|166|33.9|29.23|B:40, A:108, C:18|10.93 / 11.53 / 10.01|28.01 / 29.96 / 37.55|394|
|ABD_equal|-4.37|1.77|11.96|31.78|2.55|-39.01|258|28.4|27.75|D:113, B:44, A:101|1.84 / 2.37 / 1.57|11.72 / 12.76 / 17.08|52|
|ABD_priority|-5.3|1.39|12.45|31.4|2.53|-42.27|258|28.7|28.18|D:112, B:43, A:103|1.38 / 1.96 / 1.27|12.64 / 13.36 / 17.68|45|
|ABD_relative|-1.07|4.89|14.73|31.4|2.53|-22.98|258|28.7|18.05|D:112, B:43, A:103|4.81 / 5.13 / 4.41|14.24 / 15.32 / 18.74|111|
|ABD_scaled|-2.39|8.49|27.4|31.08|2.6|-40.69|251|28.4|33.17|D:109, B:40, A:102|8.67 / 9.1 / 7.66|27.61 / 29.36 / 36.42|277|
|ABCD_equal|-5.28|0.56|10.11|30.63|2.48|-47.57|271|28.3|29.81|D:113, B:42, A:98, C:18|0.66 / 1 / 0.53|9.78 / 10.74 / 14.82|29|
|ABCD_priority|-6.2|0.16|10.7|30.26|2.47|-49.98|271|28.6|30.16|D:112, B:41, A:100, C:18|0.27 / 0.61 / -0.01|10.73 / 11.46 / 15.56|20|
|ABCD_relative|-1.92|3.98|13.7|30.26|2.47|-28.81|271|28.6|18.66|D:112, B:41, A:100, C:18|3.83 / 4.11 / 3.33|13.28 / 14.16 / 17.81|65|
|ABCD_scaled|-3.03|7.67|26.31|30.19|2.53|-44.86|265|28.4|34.59|D:109, B:38, A:100, C:18|7.79 / 8.22 / 6.77|26.37 / 27.95 / 35.42|206|
|AD_equal|-3.2|2.33|11.37|33.04|2.54|-35.04|227|28.6|23.96|D:116, A:111|2.4 / 2.74 / 1.91|11.06 / 11.66 / 15.37|48|
|AD_priority|-3.32|2.37|11.67|32.89|2.56|-35.55|225|28.8|24|D:114, A:111|2.41 / 2.84 / 1.96|11.4 / 12.1 / 15.87|52|
|AD_relative|-0.36|5.1|14|32.89|2.56|-20.54|225|28.8|17.18|D:114, A:111|5.05 / 5.42 / 4.44|13.85 / 14.07 / 17.92|124|
|AD_scaled|-1.44|9.22|28.26|31.82|2.65|-36.83|220|28.5|31.5|D:114, A:106|9.37 / 9.8 / 8.14|28.24 / 29.27 / 36.94|306|
## Original strict range results
[Completed run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50645057975) · [code](scripts/st275_multisetup.py). No C/D trades, so all combinations with C/D reduce to A or A+B. 
|Profile|Development CAGR %|Full CAGR %|Holdout CAGR %|WR %|RR|DD %|Closed trades|Mean holding days|Mean exposure %|Closed by sleeve|Full median bootstrap CAGR 21/63/126 %|Holdout median bootstrap CAGR 21/63/126 %|Full joint pass /1000 (21)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|
|A|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|14.13|A:119|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|
|A_scaled|3.07|13|30|36.28|3.66|-29.54|113|36.7|24.46|A:113|13.01 / 13.21 / 11.66|29.2 / 30.7 / 38.64|574|
|B|-2.67|-1.32|0.73|27.27|1.81|-20.99|55|31.7|6.84|B:55|-1.32 / -1.14 / -0.98|0.8 / 0.94 / 1.9|0|
|C|0|0|0|–|–|0|0|–|0||0 / 0 / 0|0 / 0 / 0|0|
|D|0|0|0|–|–|0|0|–|0||0 / 0 / 0|0 / 0 / 0|0|
|AB_equal|-2.06|4.47|15.3|32.69|3.24|-27.19|156|34.3|18.97|B:47, A:109|4.37 / 4.81 / 4.08|15.07 / 16.14 / 20.15|121|
|AB_priority|-1.85|4.6|15.3|33.33|3.18|-27.19|156|34.3|18.92|B:46, A:110|4.51 / 4.96 / 4.22|15.07 / 16.14 / 20.15|128|
|AB_relative|-0.06|5.68|15.1|33.33|3.18|-20.16|156|34.3|15.32|B:46, A:110|5.53 / 5.89 / 5.05|14.66 / 15.55 / 19.11|165|
|AB_scaled|1.76|12.22|30.24|32.45|3.33|-32.74|151|34.2|27.15|B:42, A:109|12.18 / 12.88 / 11.22|30.02 / 31.68 / 39.63|456|
|ABC_equal|-2.06|4.47|15.3|32.69|3.24|-27.19|156|34.3|18.97|B:47, A:109|4.37 / 4.81 / 4.08|15.07 / 16.14 / 20.15|121|
|ABC_priority|-1.85|4.6|15.3|33.33|3.18|-27.19|156|34.3|18.92|B:46, A:110|4.51 / 4.96 / 4.22|15.07 / 16.14 / 20.15|128|
|ABC_relative|-0.06|5.68|15.1|33.33|3.18|-20.16|156|34.3|15.32|B:46, A:110|5.53 / 5.89 / 5.05|14.66 / 15.55 / 19.11|165|
|ABC_scaled|1.76|12.22|30.24|32.45|3.33|-32.74|151|34.2|27.15|B:42, A:109|12.18 / 12.88 / 11.22|30.02 / 31.68 / 39.63|456|
|ABD_equal|-2.06|4.47|15.3|32.69|3.24|-27.19|156|34.3|18.97|B:47, A:109|4.37 / 4.81 / 4.08|15.07 / 16.14 / 20.15|121|
|ABD_priority|-1.85|4.6|15.3|33.33|3.18|-27.19|156|34.3|18.92|B:46, A:110|4.51 / 4.96 / 4.22|15.07 / 16.14 / 20.15|128|
|ABD_relative|-0.06|5.68|15.1|33.33|3.18|-20.16|156|34.3|15.32|B:46, A:110|5.53 / 5.89 / 5.05|14.66 / 15.55 / 19.11|165|
|ABD_scaled|1.76|12.22|30.24|32.45|3.33|-32.74|151|34.2|27.15|B:42, A:109|12.18 / 12.88 / 11.22|30.02 / 31.68 / 39.63|456|
|ABCD_equal|-2.06|4.47|15.3|32.69|3.24|-27.19|156|34.3|18.97|B:47, A:109|4.37 / 4.81 / 4.08|15.07 / 16.14 / 20.15|121|
|ABCD_priority|-1.85|4.6|15.3|33.33|3.18|-27.19|156|34.3|18.92|B:46, A:110|4.51 / 4.96 / 4.22|15.07 / 16.14 / 20.15|128|
|ABCD_relative|-0.06|5.68|15.1|33.33|3.18|-20.16|156|34.3|15.32|B:46, A:110|5.53 / 5.89 / 5.05|14.66 / 15.55 / 19.11|165|
|ABCD_scaled|1.76|12.22|30.24|32.45|3.33|-32.74|151|34.2|27.15|B:42, A:109|12.18 / 12.88 / 11.22|30.02 / 31.68 / 39.63|456|
|AD_equal|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|14.13|A:119|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|
|AD_priority|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|14.13|A:119|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|
|AD_relative|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|14.13|A:119|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|
|AD_scaled|3.07|13|30|36.28|3.66|-29.54|113|36.7|24.46|A:113|13.01 / 13.21 / 11.66|29.2 / 30.7 / 38.64|574|
## Interpretation
A-only at 3% nominal risk: 13.00% historical CAGR, 30.00% holdout, 36.28% WR, RR3.66, DD−29.54%, 113 trades, mean exposure24.46%; 21-block full p5/median/p95 1.67/13.01/28.29%; 63/126 medians13.21/11.66%, joint574/618/546. AB scaled 12.22% 10y, 30.24% holdout, WR32.45%, RR3.33, DD−32.74%, 151 trades; worse than A-only at same risk, demonstrates better CAGR not diversification alpha. Adding C lowers 10y from 12.22% to 11.14%; adding D lowers to 8.49%; adding both lowers to 7.67%. At original A1%, others1/3%, AB 5.68%, ABD4.89%, ABC5.53%, ABCD3.98%, A alone5.75%. No alternative supports upgrading v1.1 at comparable risk. D standalone −3.89% CAGR, WR29.23%, realized RR1.32 despite projected >=2R (fixed TP and early trailing exits do not guarantee ≥2 realized); mean/median hold19.8/12 days. C sample only20 trades, weak evidence. A-only 3% risk fundamentally changes risk profile; use as separate stress-test, not a change to live allocation. All alternatives tested historically on repeatedly inspected archive; no new prospective holdout. Archive limitations and cost assumptions as benchmark.
