# ST275 v1.0 — one-factor gate ablation (20 Dec 2026)
Research only. [Frozen benchmark](TRADING-BENCHMARK-ST275.md) unchanged; no live change. [Completed run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50637085622); [source script](scripts/st275_gate_ablation.py). Same matched artifact 50629498551; 905 matched histories, 2,413 sessions 2016-12-19–2026-12-18; 6,931 maximal candidate observations after relaxing the studied filters. Benchmark assertion exactly replicated 5.14% full CAGR, 34.59% WR, 3.33 realized reward/risk, −20.69% DD, 133 closed, holdout 12.26%, 35.59% WR, 4.60 RR, 59 trades. 
31 profiles, one factor changed from baseline, no joint optimization. Support threshold 0/1/2/3/5% or removed; paired lower-low+lower-high markdown veto remains, including when support threshold removed. Weekly loss thresholds 3/5/7.5/10% or off; monthly 7.5/10/15/20% or off. Impulse min 5/10/15% or off; max 60/80/100/150% or off; both off also tested. Momentum 63 days 40/60/80/100% or off; ATR(10)/price 8/10/12/15/20% or off. All other filters (including non-parabolic veto), costs, sizing and exit unchanged. `None` means filter disabled; decimal thresholds in profile name. All bootstrap paths are 1,000 paired resamples per block length (21/63/126 trading sessions), separately for full history and prior holdout. Target joint: CAGR>=10%, WR>30%, RR>=2. No future independent holdout yet. 
## Results
|Profile|Train CAGR %|Full CAGR %|Full WR %|Full RR|Full DD %|Full closed|Mean holding days|Holdout CAGR %|Holdout WR %|Holdout RR|Full bootstrap median CAGR 21/63/126 %|Holdout bootstrap median CAGR 21/63/126 %|Full joint/1000 (21)|Holdout joint/1000 (21)|Full paired CAGR delta p2.5/median/p97.5 pp (21)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---|
|st275|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|support_0|0.73|5.08|34.35|3.36|-20.7|131|33.8|12.09|35.09|4.72|4.82 / 5.31 / 4.58|11.52 / 12.23 / 15.86|132|444|-0.43 / -0.05 / 0.24|
|support_0.02|0.6|5.06|34.81|3.26|-20.7|135|33.3|12.26|35.59|4.6|4.75 / 5.3 / 4.58|11.5 / 12.47 / 16.04|134|460|-0.35 / -0.07 / 0.12|
|support_0.03|0.22|4.83|33.58|3.36|-20.7|137|33.1|12.26|35.59|4.6|4.67 / 5.06 / 4.29|11.5 / 12.47 / 16.04|118|460|-1.03 / -0.25 / 0.07|
|support_0.05|0.29|4.66|33.57|3.29|-21.53|140|34.1|11.7|34.43|4.58|4.49 / 4.9 / 4.11|11.01 / 11.79 / 15.39|114|430|-1.27 / -0.41 / 0.07|
|support_None|0.5|4.79|34.04|3.25|-21.51|141|34.5|11.7|34.43|4.58|4.61 / 5.03 / 4.29|11.01 / 11.79 / 15.39|126|430|-1.19 / -0.3 / 0.37|
|week_0.03|0.42|3.79|32.82|3.22|-20.69|131|33.5|9.1|33.33|4.38|3.44 / 3.97 / 3.24|8.24 / 8.59 / 12.01|65|301|-3.56 / -1.27 / 0.21|
|week_0.075|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|week_0.1|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|week_None|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|month_0.075|0.73|5.24|34.85|3.33|-19.9|132|33.9|12.54|36.21|4.61|4.98 / 5.47 / 4.74|11.78 / 12.81 / 16.5|139|473|0 / 0.1 / 0.35|
|month_0.15|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|month_0.2|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|month_None|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|impmin_0.05|0.06|4.57|33.1|3.3|-20.75|142|33.2|11.84|33.87|4.71|4.34 / 4.79 / 4.05|11.04 / 11.94 / 15.63|104|418|-1.29 / -0.54 / 0.08|
|impmin_0.15|1.24|4.68|35.79|3.6|-20.55|95|37.9|10.14|34.78|5.14|4.38 / 4.52 / 4.18|8.94 / 9.8 / 12.9|104|335|-4.26 / -0.38 / 2.64|
|impmin_None|0.06|4.57|33.1|3.3|-20.75|142|33.2|11.84|33.87|4.71|4.34 / 4.79 / 4.05|11.04 / 11.94 / 15.63|104|418|-1.29 / -0.54 / 0.08|
|impmax_0.6|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|impmax_1.0|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|impmax_1.5|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|impmax_None|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|impulse_off|0.06|4.57|33.1|3.3|-20.75|142|33.2|11.84|33.87|4.71|4.34 / 4.79 / 4.05|11.04 / 11.94 / 15.63|104|418|-1.29 / -0.54 / 0.08|
|momentum_0.4|0.59|5.75|36.13|3.47|-18.55|119|35.7|14.17|39.62|4.72|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|578|-1 / 0.74 / 2.01|
|momentum_0.8|0.07|4.57|33.09|3.34|-21.54|139|32.9|11.86|34.43|4.65|4.26 / 4.72 / 4.18|11.09 / 12.16 / 15.75|105|439|-1.36 / -0.54 / -0.02|
|momentum_1.0|-0.11|4.64|33.57|3.25|-21.52|143|32|12.35|35.94|4.39|4.29 / 4.78 / 4.18|11.62 / 12.6 / 16.29|111|466|-1.49 / -0.49 / 0.32|
|momentum_None|0.85|4.92|32.68|3.38|-24.74|153|31.5|11.43|32.39|4.65|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|atr_0.08|0.71|5.23|34.35|3.4|-19.88|131|33.9|12.54|36.21|4.61|4.91 / 5.41 / 4.59|11.63 / 12.52 / 16.08|132|468|-0.15 / 0.03 / 0.24|
|atr_0.1|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|atr_0.15|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|atr_0.2|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|atr_None|0.73|5.14|34.59|3.33|-20.69|133|33.7|12.26|35.59|4.6|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|

## Key findings
- Return63 <40% strongest full CAGR (5.75%), holdout 14.17%, full WR36.13%, RR3.47, DD−18.55%, 119 closed, average hold35.7 and median24 days. Full bootstrap median 5.55/5.93/4.98%, 21-session paired 95% delta −1.00/+0.74/+2.01 pp (crosses zero); holdout medians 13.37/14.18/17.78%, joint 578/619/718. Train CAGR 0.59% vs benchmark 0.73%: not independently validated. Monthly veto 7.5% increases full CAGR by 0.10pp and eliminates one net closed trade. ATR8% increases by 0.09pp, only two fewer net trades. Potential overlap; do not add gains arithmetically.
- Removing weekly/monthly shock gates, upper impulse threshold and ATR cap gives same portfolio outcomes individually in this sample; likely other filters already constrain eligible entries. This does not prove irrelevance in future, or jointly. Support removal reduces CAGR even with remaining paired structural veto. Removing minimum impulse and momentum cap increases transaction count but decreases return. Most profitable profile has fewer trades than benchmark.
- Development-only hurdle (train CAGR >= baseline+0.25pp, >=20 closed, WR>30%, RR>=2, DD no worse, mean hold<=90 days): only impulse min15% passes (train 1.24%, WR36.73%, RR2.25, DD−13.64%, 49 closed); full 4.68% and holdout 10.14% both inferior to benchmark. Keep SFS-275 frozen. No full CAGR >=10% or 15%, no full median bootstrap CAGR >=10%; do not confuse holdout with 10-year performance.
## Continuous portfolio annual returns (%)
|Year|Frozen|Momentum <40%|Monthly 7.5%|ATR <8%|Impulse min15%|
|---|---:|---:|---:|---:|---:|
|2016|0|0|0|0|0|
|2017|7.21|8.32|7.21|7.21|10.89|
|2018|2.19|2.18|2.19|2.19|3.22|
|2019|-3.53|-3.56|-3.53|-3.53|-5.72|
|2020|-6.2|-4.27|-6.2|-6.35|-2.47|
|2021|14.17|10.72|14.17|14.19|8.56|
|2022|-7.66|-8.42|-7.66|-7.65|-5.74|
|2023|1.3|2.31|1.3|1.3|3.36|
|2024|-3.85|-1.27|-3.85|-3.75|-2.98|
|2025|42.73|43.31|42.73|42.71|29.22|
|2026|13.57|16.63|14.7|14.67|13.17|
2016 and 2026 partial-year observations. Annual numbers not independent trials. Results based on already-inspected historical holdout and dependent block resampling; not proof of future probabilities or alpha. See frozen benchmark data/fees/dividend/survivorship limitations.