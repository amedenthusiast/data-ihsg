# Divergence ablation and Supertrend activation at 1R
Validated run: https://github.com/amedenthusiast/data-ihsg/actions/runs/50632273559.
Same preserved 142-month KSEI archive, 905 matched stocks, 2413 sessions (2016-12-19–2026-12-18). 3912 uptrend structure candidate observations before momentum requirement. Exact fixed-TP net-flow3 baseline reproduced. 24 profiles: divergence required, removed entirely (unfiltered), reversal alternative; fixed TP control, full-position Supertrend ATR(10)x2/x2.5/x3; no volume gate vs mean pullback V/MA50<1. All maintain net3 flow and technical uptrend/deep fib 61.8–78.6%, structural stop, market shock filter, liquidity, fee/slippage and capital risk, and same pre-entry net projected Fibonacci target >=2R; ST arms do not exit at target. 

## Execution
Initial structural stop remains until first daily high reaches net +1R (gross price threshold accounts for both sides' costs). If stop and activation occur in same daily candle, stop takes priority. At activation close and subsequent closes, bullish Supertrend band ratchets stop only upward; bearish flip exits next tradable open. No partial TP. Stop update first effective next session; gap filled at opening if breached. 365-day time cap maintained. Full 10y and development/holdout separate. 100 shared 21-session bootstrap paths per variant on previously observed 2023–2026 holdout. R:R ratio realized mean win-R / mean loss-R, not projected R. Comparators for paired deltas are same exit, divergence required, no volume filter.

## All results
|Confirmation|Exit|Volume|Training CAGR %|Full CAGR %|Full WR %|Full RR|Full DD %|Closed trades|Activation count|Mean hold days|Holdout CAGR %|Holdout WR %|Holdout RR|Holdout trades|Bootstrap CAGR p5/median/p95 %|Bootstrap median WR %|Bootstrap median RR|Joint target /100|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
|divergence|fixed|none|-0.07|1.07|34.88|2.64|-5.43|43|0|50|2.83|43.48|2.42|23|-0.54 / 2.59 / 6.19|42.86|2.39|0|
|divergence|fixed|pullback_mean_lt_ma50|-0.48|0.95|36.67|2.62|-6.42|30|0|41.4|3.17|53.33|2.37|15|0.28 / 3.06 / 6.04|53.59|2.39|0|
|divergence|st2|none|-0.86|-0.51|47.73|0.83|-9.34|44|24|32.2|0.01|56.52|0.78|23|-1.9 / -0.05 / 1.81|57.14|0.79|0|
|divergence|st2|pullback_mean_lt_ma50|-1.09|-0.49|48.39|0.7|-9.12|31|17|29.2|0.42|66.67|0.75|15|-1.12 / 0.46 / 1.78|68.75|0.84|0|
|divergence|st25|none|-1.12|0.3|44.44|1.44|-10.26|45|24|37.9|2.53|54.17|1.81|24|-0.24 / 2.6 / 6.65|54.17|1.79|0|
|divergence|st25|pullback_mean_lt_ma50|-1.2|0.55|45.16|1.69|-9.33|31|17|35.2|3.28|66.67|2.32|15|0.45 / 3.35 / 7.84|67.54|2.32|1|
|divergence|st3|none|-1.39|-0.23|38.64|1.44|-12.46|44|24|41.2|1.54|43.48|2.16|23|-1.15 / 1.76 / 6.29|44.44|1.98|0|
|divergence|st3|pullback_mean_lt_ma50|-1.32|0.16|38.71|1.77|-10.33|31|17|38.3|2.46|53.33|2.83|15|-0.34 / 2.72 / 7.37|53.33|2.55|0|
|unfiltered|fixed|none|-5.13|-5.76|23.66|2.6|-52.1|355|0|39.4|-7.8|23.87|2.43|155|-16.8 / -8.1 / 2.16|23.96|2.46|0|
|unfiltered|fixed|pullback_mean_lt_ma50|-4.69|-5.26|24.25|2.43|-43.15|301|0|35.7|-6.56|25.19|2.25|131|-15 / -7.34 / 0.54|25.17|2.26|0|
|unfiltered|st2|none|-9.88|-10.07|30.7|1.42|-67.69|430|163|26.8|-10.46|28.57|1.66|189|-20.65 / -10.76 / 1.48|29.45|1.64|0|
|unfiltered|st2|pullback_mean_lt_ma50|-6.01|-5.73|32.76|1.53|-49.57|351|140|23.9|-5.25|32.1|1.71|162|-13.15 / -5.24 / 5.31|32.84|1.69|0|
|unfiltered|st25|none|-6.71|-8.22|29.46|1.66|-62.14|404|154|31.2|-10.05|27.68|1.73|177|-21.3 / -9.74 / 1|28.33|1.67|0|
|unfiltered|st25|pullback_mean_lt_ma50|-3.42|-3.29|29.94|2.04|-42.94|334|131|28.2|-2.71|29.14|2.24|151|-13.63 / -3.49 / 12.07|29.4|2.22|4|
|unfiltered|st3|none|-5.66|-6.83|27.32|2.01|-63.46|377|150|34.6|-7.71|25|2.36|168|-20.71 / -7.28 / 6.21|25.43|2.38|2|
|unfiltered|st3|pullback_mean_lt_ma50|-3.8|-4.39|27.13|2.18|-47.83|317|126|31.9|-4.57|27.08|2.26|144|-15.22 / -4.41 / 10.51|27.67|2.3|1|
|reversal|fixed|none|-4.2|-3.57|23|2.67|-37.44|213|0|38.5|-2.61|25.49|2.59|102|-10.29 / -3.43 / 3.5|24.65|2.62|0|
|reversal|fixed|pullback_mean_lt_ma50|-2.39|-3.29|21.85|2.62|-29.81|151|0|38.7|-4.59|21.62|2.52|74|-10.28 / -5.75 / 0.13|20.12|2.55|0|
|reversal|st2|none|-5.53|-3.78|32.58|1.53|-40.86|221|83|25.4|-1.13|36.45|1.66|107|-7.03 / -1.54 / 6.01|36.22|1.65|0|
|reversal|st2|pullback_mean_lt_ma50|-3.31|-3.01|31.61|1.53|-30.86|155|57|24.4|-2.55|31.58|1.75|76|-8.17 / -3.2 / 3.51|31.3|1.79|0|
|reversal|st25|none|-5.25|-2.75|27.85|2.13|-39.73|219|82|29.1|1.01|28.57|2.73|105|-6.45 / 0.36 / 10.54|28.51|2.82|4|
|reversal|st25|pullback_mean_lt_ma50|-2.57|-2.15|27.27|2.15|-31.05|154|57|28.4|-1.5|25.33|2.63|75|-7.52 / -2.25 / 7.3|25.31|2.66|0|
|reversal|st3|none|-2.07|-1.29|26.54|2.63|-31.07|211|77|34|0.43|24.49|3.33|98|-7.89 / -0.99 / 9.81|24.72|3.19|1|
|reversal|st3|pullback_mean_lt_ma50|-0.57|-1.62|25.49|2.54|-26.97|153|56|32.5|-2.63|25.68|2.32|74|-9.01 / -3.09 / 4.5|26.71|2.25|0|

Full 10-year fixed TP divergence baseline 43 trades,+1.07% CAGR; removing divergence entirely 355 trades,-5.76% CAGR. With pullback volume filter 30 vs 301 trades and +0.95% vs -5.26% CAGR. Best no-divergence trailing variant ST2.5 + pullback volume, 334 trades, CAGR -3.29%, WR 29.94%, RR2.04, DD -42.94%; holdout -2.71%, bootstrap median -3.49%, 4/100 joint-target paths only. ST2.5 with divergence and pullback volume holdout +3.28%/66.67%/2.32, full +0.55%/45.16%/1.69. No profile passes all target metrics over a decade; no live deployment. Low sample sizes for divergence arms, 135 candidate stocks excluded, missing June 2017, no point-in-time granular holders/fundamentals, prior holdout accessed, adjusted OHLC/volume and tick limits, no dividends. Higher trade count without positive expectancy does not imply improved CAGR.
