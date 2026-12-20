# Preserved uptrend references; price acceleration and IHSG structure
[Successful run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50633741233). Same validated archive, 905 matched stocks, 142/143 ownership months, 2,413 sessions 2016-12-19–2026-12-18, 4,274 candidate observations. 32 profiles, 100 shared 21-session bootstrap paths on previously examined 2023–2026 holdout. Both prior reference configurations reproduced exactly. No live changes.

## Design
Reference A fixed: legacy divergence, fib 61.8–78.6%, low-volume pullback, net3 flow, fixed TP, annual return cap 150%, veto daily index drop >=1%. Reference B ST: strict regular OR hidden divergence, fib 50–78.6%, low-volume pullback, net3 flow, full-position ST ATR(10)x2.5 active at net +1R, annual return cap 150%, **no** daily index shock veto. Both retain weekly and monthly index shock filters, same structural stop, annual-return and trend safety floors, 63-session momentum cap, price/turnover, target projection >=2R, fee/slippage, risk and max 6 positions.

Annual options: original 150% cap, none, pace (veto 21-session gain >25% and >2x compounded per-21-session gain over preceding 63 sessions, or >40% absolute), 21-session absolute cap 40%. Pace and 21-day cap are algorithmic proxies, not validated identification of parabolic moves. Index options: daily 1%; none; break veto (close at least 99% latest confirmed swing low); markdown veto (no break, plus reject both latest low and latest high >1% below previous same-type pivots). Pivot confirmed 10 sessions later; no future pivots.

## Findings
- Fixed reference remains best fixed-TP CAGR history and holdout: full 0.95% CAGR, WR36.67%, RR2.62, DD -6.42%; holdout 3.17%, WR53.33%, RR2.37, DD -4.12%, 15 closed trades; no new fixed profile improves all descriptive metrics.
- ST reference reproduced: full 0.02% CAGR, WR34.25%, RR2.00, DD -31.76%, 146 trades; holdout 4.64%, WR32.86%, RR3.06, DD -14.10%, 70 trades; bootstrap median CAGR 5.23%.
- New ST candidate (annual cap removed OR replaced with pace OR 21-session cap; all three same outcome, so acceleration filter nonbinding here) + markdown veto: full CAGR 3.72%, WR36.57%, RR2.66, DD -16.39%, 134 trades; holdout CAGR 7.33%, WR37.29%, RR3.21, DD -11.29%, 59 trades; bootstrap median 9.38%, p5/p95 -1.63/+19.82%; median WR39.09%, RR3.14; 37/100 jointly pass targets vs 18/100 reference. Paired delta 95% p2.5/median/p97.5 -1.76/+3.53/+9.14 pp; 89/100 beat CAGR. Descriptively nonworse in all full and holdout CAGR/WR/RR/DD but trades reduced. Not evidence of statistical significance or future performance. Keep pace safeguard as research alternative, not proven added value (identical to no cap). Lower full CAGR than target 10%; holdout already observed, repeated multiple tests. Fixed profile remains independent reference, do not replace.
- ST annual150 + break veto also meets all descriptive metric comparisons vs ST reference (full 0.38%, holdout 5.50%; bootstrap median 6.47%). Other improvements have tradeoffs.

## All 32 profiles
|Reference|Annual mode|IHSG mode|Train CAGR %|Full CAGR %|Full WR %|Full RR|Full DD %|Full trades|Holdout CAGR %|Holdout WR %|Holdout RR|Holdout DD %|Holdout trades|Bootstrap CAGR p5/median/p95|Boot median WR|Boot median RR|Joint pass /100|Delta p2.5/med/p97.5|Nonworse full|Nonworse holdout|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---|---|
|fixed_reference|annual150|daily|-0.48|0.95|36.67|2.62|-6.42|30|3.17|53.33|2.37|-4.12|15|0.28/ 3.06/ 6.04|53.59|2.39|0|0/ 0/ 0|true|true|
|fixed_reference|annual150|none|-0.22|0.8|35.29|2.54|-7.3|34|2.39|44.44|2.42|-5.08|18|-0.72/ 2.05/ 5.74|41.67|2.43|0|-1.83/ -0.78/ -0.24|false|false|
|fixed_reference|annual150|break_veto|-0.06|0.77|35.71|2.61|-6.42|28|2.04|46.15|2.48|-4.21|13|-1.13/ 1.97/ 5.21|46.41|2.53|0|-3.42/ -1.11/ 0.35|false|false|
|fixed_reference|annual150|markdown_veto|-0.25|0.76|41.18|2.56|-4.55|17|2.32|80|2.57|-1.91|5|0.39/ 2.07/ 4.24|80|2.48|0|-4.02/ -0.73/ 2.14|false|false|
|fixed_reference|none|daily|-0.69|0.79|33.33|2.56|-12.14|45|3.08|45.45|2.4|-4.08|22|-0.68/ 3.07/ 6.15|43.74|2.4|0|-1.82/ -0.12/ 1.53|false|false|
|fixed_reference|none|none|-0.6|0.55|32|2.51|-12.48|50|2.31|40|2.42|-5.06|25|-1.4/ 2.1/ 5.45|37.8|2.41|0|-3.06/ -0.92/ 1.01|false|false|
|fixed_reference|none|break_veto|-0.45|0.5|31.82|2.56|-11.4|44|1.97|40|2.47|-3.99|20|-1.65/ 1.99/ 5.21|40.31|2.48|0|-3.75/ -1.37/ 1.03|false|false|
|fixed_reference|none|markdown_veto|-0.16|0.88|37.93|2.5|-7.56|29|2.5|54.55|2.49|-2.93|11|0.27/ 2.32/ 4.49|53.33|2.47|0|-4.15/ -0.51/ 2.83|false|false|
|fixed_reference|pace|daily|-0.69|0.79|33.33|2.56|-12.14|45|3.08|45.45|2.4|-4.08|22|-0.68/ 3.07/ 6.15|43.74|2.4|0|-1.82/ -0.12/ 1.53|false|false|
|fixed_reference|pace|none|-0.6|0.55|32|2.51|-12.48|50|2.31|40|2.42|-5.06|25|-1.4/ 2.1/ 5.45|37.8|2.41|0|-3.06/ -0.92/ 1.01|false|false|
|fixed_reference|pace|break_veto|-0.45|0.5|31.82|2.56|-11.4|44|1.97|40|2.47|-3.99|20|-1.65/ 1.99/ 5.21|40.31|2.48|0|-3.75/ -1.37/ 1.03|false|false|
|fixed_reference|pace|markdown_veto|-0.16|0.88|37.93|2.5|-7.56|29|2.5|54.55|2.49|-2.93|11|0.27/ 2.32/ 4.49|53.33|2.47|0|-4.15/ -0.51/ 2.83|false|false|
|fixed_reference|ret21cap|daily|-0.69|0.79|33.33|2.56|-12.14|45|3.08|45.45|2.4|-4.08|22|-0.68/ 3.07/ 6.15|43.74|2.4|0|-1.82/ -0.12/ 1.53|false|false|
|fixed_reference|ret21cap|none|-0.6|0.55|32|2.51|-12.48|50|2.31|40|2.42|-5.06|25|-1.4/ 2.1/ 5.45|37.8|2.41|0|-3.06/ -0.92/ 1.01|false|false|
|fixed_reference|ret21cap|break_veto|-0.45|0.5|31.82|2.56|-11.4|44|1.97|40|2.47|-3.99|20|-1.65/ 1.99/ 5.21|40.31|2.48|0|-3.75/ -1.37/ 1.03|false|false|
|fixed_reference|ret21cap|markdown_veto|-0.16|0.88|37.93|2.5|-7.56|29|2.5|54.55|2.49|-2.93|11|0.27/ 2.32/ 4.49|53.33|2.47|0|-4.15/ -0.51/ 2.83|false|false|
|st_reference|annual150|daily|-3.91|-2.43|31.88|1.57|-36.14|138|-0.02|32.31|2.15|-14.01|65|-5.55/ 0.31/ 7.82|33.07|1.98|1|-12.51/ -5.49/ 1.99|false|false|
|st_reference|annual150|none|-3.03|0.02|34.25|2|-31.76|146|4.64|32.86|3.06|-14.1|70|-3.58/ 5.23/ 16.47|33.33|2.97|18|0/ 0/ 0|true|true|
|st_reference|annual150|break_veto|-2.96|0.38|34.56|2.05|-30|136|5.5|34.38|3.15|-12.23|64|-1.92/ 6.47/ 16.66|34.63|3.05|24|-0.53/ 0.93/ 2.43|true|true|
|st_reference|annual150|markdown_veto|-2.38|0.64|33.94|2.21|-24.48|109|5.44|34|3.48|-9.63|50|-2.08/ 6.42/ 16.47|33.65|3.37|19|-2.91/ 0.97/ 4.92|false|true|
|st_reference|none|daily|-0.48|0.28|34.32|2.02|-26.66|169|1.58|34.67|2.21|-16.06|75|-5.7/ 2.42/ 10.29|34.88|2.09|4|-10.8/ -3.61/ 4.11|true|false|
|st_reference|none|none|0.3|2.71|35.96|2.32|-25.17|178|6.24|35|2.93|-16.13|80|-3.11/ 7.98/ 18.95|35.34|2.84|32|-1.47/ 2.35/ 5.54|true|false|
|st_reference|none|break_veto|0.5|3.14|36.14|2.42|-21.24|166|7.1|36.49|2.99|-14.29|74|-1.62/ 8.7/ 19.44|37.17|2.94|36|-0.31/ 2.94/ 7.07|true|false|
|st_reference|none|markdown_veto|1.44|3.72|36.57|2.66|-16.39|134|7.33|37.29|3.21|-11.29|59|-1.63/ 9.38/ 19.82|39.09|3.14|37|-1.76/ 3.53/ 9.14|true|true|
|st_reference|pace|daily|-0.48|0.28|34.32|2.02|-26.66|169|1.58|34.67|2.21|-16.06|75|-5.7/ 2.42/ 10.29|34.88|2.09|4|-10.8/ -3.61/ 4.11|true|false|
|st_reference|pace|none|0.3|2.71|35.96|2.32|-25.17|178|6.24|35|2.93|-16.13|80|-3.11/ 7.98/ 18.95|35.34|2.84|32|-1.47/ 2.35/ 5.54|true|false|
|st_reference|pace|break_veto|0.5|3.14|36.14|2.42|-21.24|166|7.1|36.49|2.99|-14.29|74|-1.62/ 8.7/ 19.44|37.17|2.94|36|-0.31/ 2.94/ 7.07|true|false|
|st_reference|pace|markdown_veto|1.44|3.72|36.57|2.66|-16.39|134|7.33|37.29|3.21|-11.29|59|-1.63/ 9.38/ 19.82|39.09|3.14|37|-1.76/ 3.53/ 9.14|true|true|
|st_reference|ret21cap|daily|-0.48|0.28|34.32|2.02|-26.66|169|1.58|34.67|2.21|-16.06|75|-5.7/ 2.42/ 10.29|34.88|2.09|4|-10.8/ -3.61/ 4.11|true|false|
|st_reference|ret21cap|none|0.3|2.71|35.96|2.32|-25.17|178|6.24|35|2.93|-16.13|80|-3.11/ 7.98/ 18.95|35.34|2.84|32|-1.47/ 2.35/ 5.54|true|false|
|st_reference|ret21cap|break_veto|0.5|3.14|36.14|2.42|-21.24|166|7.1|36.49|2.99|-14.29|74|-1.62/ 8.7/ 19.44|37.17|2.94|36|-0.31/ 2.94/ 7.07|true|false|
|st_reference|ret21cap|markdown_veto|1.44|3.72|36.57|2.66|-16.39|134|7.33|37.29|3.21|-11.29|59|-1.63/ 9.38/ 19.82|39.09|3.14|37|-1.76/ 3.53/ 9.14|true|true|

Nonworse compares observed CAGR, WR, realized RR and maximum drawdown simultaneously to own fixed reference. It is descriptive only, not a formal noninferiority test; bootstrap resamples realized paths, not simulated OHLC. Missing June 2017, 135 ticker histories excluded, point-in-time fundamental and individual 1%/5% holdings incomplete, no dividend credit, split-adjusted prices/ticks and assumed transaction costs. Repeated examination of holdout prevents independent prospective validation. No live deployment.
