# Uptrend divergence + KSEI flow + Wyckoff-inspired volume
Run: https://github.com/amedenthusiast/data-ihsg/actions/runs/50631011782
Archive: validated 142/143 KSEI months, 905 eligible ticker histories, 2,413 sessions 2016-12-19–2026-12-18; 1,561 candidate observations; exact original divergence baseline replicated. 2016–2022 development, 2023–2026 exploratory holdout already viewed in prior work. All 84 profiles tested on same 100 paired 21-session moving-block resamples of holdout (not synthetic OHLC paths, not independent parameter trials). CAGR annualized portfolio marked to market, WR closed trades, realized RR mean winning R divided by mean absolute losing R, undefined with no winners or losers. Max 1% equity risk per trade, 6 positions, buy/sell fee 0.35/0.45%, slippage 0.2% each side. No change to live strategy.

## Profiles
Flow none: matched technical control. rank: rank by score only. net3: local individual net reduction >=0.10 pp and one specific institutional category net increase >=0.10 pp over three months, with 4 consecutive ownership snapshots, available from month M+2. loose3/loose6: same category concurrent retail decrease/institution accumulation >=0.02pp each on >=2/3 or >=4/6 months and cumulative >=0.10pp. strict3: all 3. retrace3: loose3 with prior retail increase retracement >=50% proxy. Local/foreign CP/IB/SC/MF/PF/IS kept separate.
Volume: none, dryup prior 5 mean volume <=85% of prior 20 mean; SOS-inspired green candle, current >=1.25x prior 20 median volume, closes in upper 35%; absorption proxy CMF20 >=0.05 and CLV>=0.5; spring proxy confirmed latest pivot within -5% to +0.5% of prior pivot low and pivot candle closes back above support, CLV>=0.55 and volume <=0.85x or >=1.25x previous 20 median; combined Wyckoff proxy (dryup AND (SOS or absorption)) OR spring. These are heuristic OHLCV proxies, not proven institutional ownership or full Wyckoff phases. Volume filters tested as entry requirements, not rankings.

## Results
Best full historical CAGR: net3 + fixed TP with no volume gate, CAGR +1.07%, WR 34.88%, realized RR 2.64, drawdown -5.43%, 43 closed positions, mean/median holding 50/25 calendar days. Holdout CAGR +2.83%, WR 43.48%, RR 2.42, 23 closed. 100 bootstrap mean CAGR 2.63%, median 2.59%, p5/p95 -0.54%/6.19%; median WR 42.86%, RR 2.39. Beats fixed TP baseline on CAGR in 90/100 and both CAGR/WR in 89/100. Paired CAGR delta p5/median/p95 -0.33/+1.75/+3.80 pp. None of 84 historical configurations reaches all targets. Across 8400 paired paths, only 2 meet all joint targets; they belong to identical baseline/rank Supertrend outcomes, not independent evidence. Volume filters reduce opportunity counts and do not improve best CAGR over net3 alone. Previous holdout was observed; no independent prospective validation. Missing June 2017, delistings/other data coverage exclusions, no historical fundamental, 1%/5% or shareholder-count filter, split-adjusted OHLC with tick-size limitation, no dividend credit.

## All 84 results
|Flow|Exit|Volume|Train CAGR %|10y CAGR %|10y WR %|10y RR|10y DD %|10y closed|Holdout CAGR %|Holdout WR %|Holdout RR|Holdout closed|Bootstrap CAGR p5/median/p95|Bootstrap mean CAGR %|Bootstrap median WR %|Bootstrap median RR|Beat both baseline /100|Joint targets /100|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
|none|fixed|none|-2.74|-1.29|23.53|2.65|-26.45|85|1.15|32.43|2.53|37|-3.52/ 0.7/ 5.52|0.85|32.26|2.49|0|0|
|none|fixed|dryup|-1.38|-1.3|20.75|2.69|-17.74|53|-1.19|22.73|2.49|22|-3.54/ -1.64/ 0.49|-1.46|21.98|2.47|3|0|
|none|fixed|sos|-0.17|-0.28|16.67|2.25|-5.21|6|-0.45|20|2.25|5|-2/ -0.5/ 0.79|-0.53|16.67|2.25|17|0|
|none|fixed|absorb|-0.67|-0.29|23.53|2.56|-9.77|17|0.29|33.33|2.41|9|-1.26/ 0.24/ 2.25|0.39|33.33|2.37|34|0|
|none|fixed|spring|-1.49|-0.99|11.76|2.61|-13.34|17|-0.22|25|2.61|8|-2.17/ -0.54/ 1.55|-0.42|20|2.61|11|0|
|none|fixed|wyckoff|-1.49|-0.66|20.83|2.52|-14.07|24|0.63|36.36|2.41|11|-1.82/ 0.27/ 2.65|0.42|33.33|2.38|32|0|
|none|half_st|none|-0.68|0.02|27.27|2.82|-14.02|44|1.09|26.32|3.88|19|-3.89/ 0.39/ 5.23|0.71|27.27|4.01|0|1|
|none|half_st|dryup|-0.91|-0.92|21.43|2.22|-14.31|28|-0.92|22.22|1.82|9|-2.83/ -1.07/ 0.43|-1.05|20|1.73|17|0|
|none|half_st|sos|0|-0.2|0|NA|-2.76|2|-0.5|0|NA|2|-1.17/ -0.48/ 0|-0.52|0|NA|0|0|
|none|half_st|absorb|-0.32|-0.27|25|1.56|-5.98|8|-0.2|33.33|1.21|3|-0.83/ -0.27/ 0.57|-0.24|33.33|1.21|23|0|
|none|half_st|spring|-0.83|-0.68|11.11|1.22|-7.96|9|-0.45|25|1.21|4|-1.57/ -0.45/ 0.56|-0.48|25|1.21|21|0|
|none|half_st|wyckoff|-0.84|-0.69|16.67|1.56|-10.7|12|-0.45|25|1.21|4|-1.57/ -0.45/ 0.56|-0.48|25|1.21|21|0|
|rank|fixed|none|-2.74|-1.29|23.53|2.65|-26.45|85|1.15|32.43|2.53|37|-3.52/ 0.7/ 5.52|0.85|32.26|2.49|0|0|
|rank|fixed|dryup|-1.38|-1.3|20.75|2.69|-17.74|53|-1.19|22.73|2.49|22|-3.54/ -1.64/ 0.49|-1.46|21.98|2.47|3|0|
|rank|fixed|sos|-0.17|-0.28|16.67|2.25|-5.21|6|-0.45|20|2.25|5|-2/ -0.5/ 0.79|-0.53|16.67|2.25|17|0|
|rank|fixed|absorb|-0.67|-0.29|23.53|2.56|-9.77|17|0.29|33.33|2.41|9|-1.26/ 0.24/ 2.25|0.39|33.33|2.37|34|0|
|rank|fixed|spring|-1.49|-0.99|11.76|2.61|-13.34|17|-0.22|25|2.61|8|-2.17/ -0.54/ 1.55|-0.42|20|2.61|11|0|
|rank|fixed|wyckoff|-1.49|-0.66|20.83|2.52|-14.07|24|0.63|36.36|2.41|11|-1.82/ 0.27/ 2.65|0.42|33.33|2.38|32|0|
|rank|half_st|none|-0.68|0.02|27.27|2.82|-14.02|44|1.09|26.32|3.88|19|-3.89/ 0.39/ 5.23|0.71|27.27|4.01|0|1|
|rank|half_st|dryup|-0.91|-0.92|21.43|2.22|-14.31|28|-0.92|22.22|1.82|9|-2.83/ -1.07/ 0.43|-1.05|20|1.73|17|0|
|rank|half_st|sos|0|-0.2|0|NA|-2.76|2|-0.5|0|NA|2|-1.17/ -0.48/ 0|-0.52|0|NA|0|0|
|rank|half_st|absorb|-0.32|-0.27|25|1.56|-5.98|8|-0.2|33.33|1.21|3|-0.83/ -0.27/ 0.57|-0.24|33.33|1.21|23|0|
|rank|half_st|spring|-0.83|-0.68|11.11|1.22|-7.96|9|-0.45|25|1.21|4|-1.57/ -0.45/ 0.56|-0.48|25|1.21|21|0|
|rank|half_st|wyckoff|-0.84|-0.69|16.67|1.56|-10.7|12|-0.45|25|1.21|4|-1.57/ -0.45/ 0.56|-0.48|25|1.21|21|0|
|net3|fixed|none|-0.07|1.07|34.88|2.64|-5.43|43|2.83|43.48|2.42|23|-0.54/ 2.59/ 6.19|2.63|42.86|2.39|89|0|
|net3|fixed|dryup|-0.02|0.31|30.77|2.69|-4.46|26|0.82|35.71|2.43|14|-1.47/ 0.6/ 2.66|0.6|33.33|2.44|41|0|
|net3|fixed|sos|0|0.12|50|2.25|-1.9|2|0.31|50|2.25|2|-0.55/ 0.16/ 1.29|0.29|50|2.25|29|0|
|net3|fixed|absorb|-0.47|-0.1|25|2.48|-4.08|8|0.48|40|2.48|5|-0.74/ 0.55/ 2.05|0.6|40|2.48|35|0|
|net3|fixed|spring|-0.33|0.01|28.57|2.61|-5.16|7|0.54|40|2.61|5|-1.1/ 0.33/ 1.99|0.42|38.75|2.61|30|0|
|net3|fixed|wyckoff|-0.65|0.16|33.33|2.41|-6.09|12|1.4|50|2.41|8|-0.36/ 1.12/ 3.17|1.27|44.44|2.38|51|0|
|net3|half_st|none|-0.17|-0.04|33.33|1.98|-4.52|21|0.17|40|1.68|10|-2/ -0.03/ 1.93|-0.03|40|1.66|43|0|
|net3|half_st|dryup|-0.19|-0.18|28.57|2.14|-4.7|14|-0.16|33.33|1.74|6|-2.1/ -0.22/ 1.08|-0.3|28.57|1.61|29|0|
|net3|half_st|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|net3|half_st|absorb|-0.47|-0.26|20|1.22|-3.08|5|0.05|50|1.22|2|-0.46/ -0.05/ 0.68|0.02|50|1.22|27|0|
|net3|half_st|spring|-0.17|-0.18|25|1.21|-3.55|4|-0.2|33.33|1.22|3|-1.21/ -0.21/ 0.75|-0.22|33.33|1.22|25|0|
|net3|half_st|wyckoff|-0.49|-0.37|16.67|1.22|-5.1|6|-0.2|33.33|1.22|3|-1.21/ -0.21/ 0.75|-0.22|33.33|1.22|25|0|
|loose3|fixed|none|-1.1|0.32|31.43|2.49|-9.28|35|2.52|42.86|2.42|21|-0.34/ 2.58/ 5.35|2.46|42.21|2.39|84|0|
|loose3|fixed|dryup|-0.8|-0.07|28.57|2.41|-6.56|21|1.08|38.46|2.42|13|-1.16/ 0.9/ 3.05|0.91|36.36|2.44|48|0|
|loose3|fixed|sos|0|0.12|50|2.25|-1.9|2|0.31|50|2.25|2|-0.55/ 0.16/ 1.29|0.29|50|2.25|29|0|
|loose3|fixed|absorb|-0.3|0.01|28.57|2.48|-3.12|7|0.48|40|2.48|5|-0.74/ 0.55/ 2.05|0.6|40|2.48|35|0|
|loose3|fixed|spring|-0.33|-0.23|16.67|2.8|-5.16|6|-0.07|25|2.8|4|-1.32/ -0.08/ 1.32|-0.08|20|2.8|19|0|
|loose3|fixed|wyckoff|-0.49|0.02|30|2.4|-5.13|10|0.79|42.86|2.4|7|-0.75/ 0.76/ 2.47|0.77|40|2.35|41|0|
|loose3|half_st|none|-0.8|-0.42|27.78|1.74|-6.04|18|0.17|40|1.68|10|-2/ -0.03/ 1.93|-0.03|40|1.66|43|0|
|loose3|half_st|dryup|-0.81|-0.55|18.18|1.84|-7.33|11|-0.16|33.33|1.74|6|-2.1/ -0.22/ 1.08|-0.3|28.57|1.61|29|0|
|loose3|half_st|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|loose3|half_st|absorb|-0.3|-0.16|25|1.22|-2.09|4|0.05|50|1.22|2|-0.46/ -0.05/ 0.68|0.02|50|1.22|27|0|
|loose3|half_st|spring|-0.17|-0.18|25|1.21|-3.55|4|-0.2|33.33|1.22|3|-1.21/ -0.21/ 0.75|-0.22|33.33|1.22|25|0|
|loose3|half_st|wyckoff|-0.32|-0.27|20|1.21|-4.14|5|-0.2|33.33|1.22|3|-1.21/ -0.21/ 0.75|-0.22|33.33|1.22|25|0|
|loose6|fixed|none|-0.24|-0.19|27.78|2.24|-7.14|18|-0.11|30|2.22|10|-2/ 0.03/ 2.1|0.04|30|2.22|35|0|
|loose6|fixed|dryup|0.02|-0.07|28.57|2.19|-4.28|7|-0.2|25|2.25|4|-1.41/ -0.18/ 0.73|-0.21|20|2.25|24|0|
|loose6|fixed|sos|0|0.02|33.33|2.25|-2.88|3|0.05|33.33|2.25|3|-1.25/ -0.01/ 1.21|0.02|25|2.25|28|0|
|loose6|fixed|absorb|-0.15|-0.29|0|NA|-2.85|3|-0.5|0|NA|2|-0.91/ -0.31/ 0|-0.38|0|NA|0|0|
|loose6|fixed|spring|0|-0.2|0|NA|-3|2|-0.51|0|NA|2|-1.32/ -0.43/ 0.04|-0.51|0|NA|0|0|
|loose6|fixed|wyckoff|0|0.02|33.33|2.25|-3.33|3|0.05|33.33|2.25|3|-1.21/ 0.06/ 1.16|0.05|25|2.25|28|0|
|loose6|half_st|none|-0.27|-0.56|12.5|1.3|-6.13|8|-1.01|0|NA|4|-2.1/ -0.93/ -0.26|-1.01|0|NA|0|0|
|loose6|half_st|dryup|-0.33|-0.4|0|NA|-4.31|4|-0.5|0|NA|2|-1.42/ -0.42/ 0.04|-0.51|0|NA|0|0|
|loose6|half_st|sos|0|-0.1|0|NA|-1.78|1|-0.25|0|NA|1|-0.8/ -0.25/ 0|-0.26|0|NA|0|0|
|loose6|half_st|absorb|-0.15|-0.19|0|NA|-1.88|2|-0.25|0|NA|1|-0.8/ -0.25/ 0|-0.26|0|NA|0|0|
|loose6|half_st|spring|0|-0.2|0|NA|-3.25|2|-0.51|0|NA|2|-1.46/ -0.43/ 0.12|-0.51|0|NA|0|0|
|loose6|half_st|wyckoff|0|-0.2|0|NA|-3.25|2|-0.51|0|NA|2|-1.46/ -0.43/ 0.12|-0.51|0|NA|0|0|
|strict3|fixed|none|-0.12|0.48|35.71|2.89|-3.12|14|1.42|50|2.93|6|-0.92/ 1.05/ 3.34|1.2|47.73|2.93|48|0|
|strict3|fixed|dryup|-0.15|0.26|37.5|2.56|-2.87|8|0.88|50|2.78|4|-0.53/ 0.64/ 2.24|0.72|50|2.78|40|0|
|strict3|fixed|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|fixed|absorb|-0.15|-0.09|0|NA|-0.9|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|fixed|spring|-0.17|-0.1|0|NA|-1|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|fixed|wyckoff|-0.17|-0.1|0|NA|-1|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|half_st|none|-0.48|0.2|40|2.07|-3.72|10|1.25|75|2|4|-0.41/ 0.85/ 2.81|1.05|75|1.99|54|0|
|strict3|half_st|dryup|-0.5|-0.14|20|2.65|-3.44|5|0.41|50|2.65|2|-0.74/ 0.25/ 1.34|0.28|45|2.65|31|0|
|strict3|half_st|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|half_st|absorb|-0.15|-0.09|0|NA|-0.9|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|half_st|spring|-0.17|-0.1|0|NA|-1|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|strict3|half_st|wyckoff|-0.17|-0.1|0|NA|-1|1|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|retrace3|fixed|none|-0.69|-0.08|23.08|3.02|-6.28|13|0.84|37.5|2.8|8|-0.98/ 0.8/ 2.6|0.85|40|2.8|37|0|
|retrace3|fixed|dryup|-0.49|0.24|33.33|2.8|-4.61|9|1.36|50|2.8|6|-0.39/ 1.18/ 3.32|1.22|50|2.8|43|0|
|retrace3|fixed|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|retrace3|fixed|absorb|-0.3|0.1|33.33|2.48|-3.12|6|0.73|50|2.48|4|-0.36/ 0.81/ 2.38|0.87|53.57|2.48|42|0|
|retrace3|fixed|spring|0|0.28|100|NA|-0.76|1|0.7|100|NA|1|0/ 0.6/ 1.74|0.7|100|NA|27|0|
|retrace3|fixed|wyckoff|-0.15|0.4|66.67|2.48|-1.51|3|1.24|100|NA|2|0.15/ 1.12/ 2.65|1.25|100|NA|50|0|
|retrace3|half_st|none|-0.52|-0.13|25|2.19|-3.37|8|0.46|50|1.93|4|-0.94/ 0.37/ 1.51|0.31|50|1.93|43|0|
|retrace3|half_st|dryup|-0.32|0.09|40|1.93|-2.61|5|0.71|66.67|1.93|3|-0.53/ 0.56/ 1.78|0.57|66.67|1.93|45|0|
|retrace3|half_st|sos|0|0|NA|NA|0|0|0|NA|NA|0|0/ 0/ 0|0|NA|NA|0|0|
|retrace3|half_st|absorb|-0.3|-0.16|25|1.22|-2.09|4|0.05|50|1.22|2|-0.46/ -0.05/ 0.68|0.02|50|1.22|27|0|
|retrace3|half_st|spring|0|0.12|100|NA|-0.88|1|0.31|100|NA|1|-0.14/ 0.26/ 0.91|0.29|100|NA|29|0|
|retrace3|half_st|wyckoff|-0.15|0.03|50|1.21|-1.46|2|0.31|100|NA|1|-0.14/ 0.26/ 0.91|0.29|100|NA|29|0|
