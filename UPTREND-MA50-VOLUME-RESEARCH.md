# Uptrend divergence + fixed TP + net3 flow: low-volume MA50 ablation
Verified run https://github.com/amedenthusiast/data-ihsg/actions/runs/50631546127. Same 142 KSEI months, 905 tickers, 2,413 sessions, 1,561 technical candidate observations, same stop, Fibonacci, sizing, fee and flow model as UPTREND-FLOW-VOLUME-RESEARCH.md. Identical baseline reproduced. 10 profiles x 100 shared moving-block bootstrap paths of 2023–2026 holdout; 2016–2022 development (already-viewed holdout, exploratory), 10-year historical performance separately. No live change.

## Volume filters
Signal_lt_ma50: signal-day volume below current 50-session simple average (including completed signal day); signal_lt_prior50: below previous 50 sessions; signal_lt_80pct: <80% current MA50. Mean3/5: previous 3/5 session mean (excluding signal) below previous 50-session mean. Three_of_five: >=3 of 5 preceding sessions below their own trailing MA50. Pivot: most recently confirmed swing-low candle volume < its MA50. Pullback_mean: from day following confirmed impulse high's actual pivot through day before signal, mean daily V/MA50 < 1, minimum 3 observations. Pullback_down: mean ratio of down-close sessions in that interval <1, minimum 2 observations. The pullback filters allow signal-day volume expansion and use no future data. All tests retain identical KSEI net3 filter and fixed TP. These are volume proxies, not definitive evidence of accumulation. 

## Results
|Filter|Train CAGR %|10y CAGR %|10y WR %|10y RR|10y max DD %|10y trades|Holdout CAGR %|Holdout WR %|Holdout RR|Holdout trades|Bootstrap CAGR p5/med/p95 %|Mean CAGR %|Median WR %|Median RR|Positive /100|Beat base CAGR /100|Beat base CAGR and WR /100|Joint targets /100|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
|none|-0.07|1.07|34.88|2.64|-5.43|43|2.83|43.48|2.42|23|-0.54/ 2.59/ 6.19|2.63|42.86|2.39|87|0|0|0|
|signal_lt_ma50|0.17|0.67|32.35|2.77|-5.46|34|1.43|36.84|2.55|19|-2.31/ 1.17/ 4.4|1.27|36.18|2.52|74|11|9|0|
|signal_lt_prior50|0.17|0.67|32.35|2.77|-5.46|34|1.43|36.84|2.55|19|-2.31/ 1.17/ 4.4|1.27|36.18|2.52|74|11|9|0|
|signal_lt_80pct|0.32|0.64|32.26|2.83|-5.39|31|1.13|35.29|2.61|17|-2.39/ 0.77/ 4.24|0.94|33.33|2.61|71|4|3|0|
|mean3_lt_ma50|-0.66|-0.03|25.81|2.87|-6.72|31|0.92|35.71|2.54|14|-2.06/ 0.9/ 3.12|0.85|35.71|2.53|72|5|1|0|
|mean5_lt_ma50|-0.25|0.61|33.33|2.58|-6.06|33|1.93|43.75|2.35|16|-0.85/ 1.95/ 4.32|1.92|43.75|2.37|88|33|29|0|
|three_of_five|-0.31|1.02|36.11|2.6|-5.75|36|3.09|50|2.31|18|-0.04/ 3.04/ 6.08|2.96|50|2.32|92|73|72|0|
|pivot_lt_ma50|-0.47|0|29.17|2.49|-6.79|24|0.71|35.71|2.38|14|-1.7/ 0.71/ 2.64|0.58|35.29|2.33|65|4|4|0|
|pullback_mean_lt_ma50|-0.48|0.95|36.67|2.62|-6.42|30|3.17|53.33|2.37|15|0.28/ 3.06/ 6.04|3.05|53.59|2.39|95|71|70|0|
|pullback_down_lt_ma50|-1.28|-0.03|26.92|2.7|-10.5|26|1.91|46.15|2.39|13|-1.25/ 1.76/ 4.58|1.82|45.8|2.41|86|24|23|0|

Baseline 10y CAGR +1.07%, holdout 2.83%. No added volume filter beats baseline full decade CAGR. Three_of_five and pullback_mean improve holdout CAGR to 3.09% and 3.17%, win rates 50% and 53.33%, but worsen train CAGR and slightly worsen full CAGR (1.02% and 0.95%). Paired bootstrap delta CAGR p5/median/p95 respectively -0.72/+0.32/+1.42 pp and -1.08/+0.38/+1.75 pp: intervals cross zero. No samples jointly pass CAGR>=10%, WR>30%, RR>=2. The positive bootstrap returns in 95/100 for pullback mean are not probabilities of future success. User's exact signal-day V<MA50 reduces holdout CAGR from 2.83% to 1.43% and WR 43.48% to 36.84%. Restricting volume during pullback rather than signal day is a research hypothesis, not proven improvement. Keep live unchanged. Prior dataset limitations persist (missing June 2017, 135 candidate tickers excluded, historical fundamental and granular holders incomplete, split-adjusted OHLC, no dividend credit).
