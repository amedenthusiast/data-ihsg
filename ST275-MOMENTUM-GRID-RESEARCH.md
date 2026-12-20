# ST275 momentum horizon grid and maximum impulse ablation — 20 Dec 2026
Research only, [frozen SFS-275](TRADING-BENCHMARK-ST275.md) and live trading bot unchanged. [Completed GitHub run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50638306553) · [source](scripts/st275_momentum_grid.py). Same archive, 905 matched stock histories, 2,413 sessions (2016-12-19–2026-12-18), 142/143 monthly KSEI coverage, 6,931 candidate observations after broad prefilter. Exact control replicated full 5.14% CAGR, holdout 12.26% CAGR, 34.59% full WR, 3.33 RR, DD −20.69%, 133 closed trades.
## Design
56 profiles = 3 horizons (21/63/126 sessions) × 9 thresholds (20–100% by 10pp) × 2 impulse maximum settings (80% or none), plus two no-momentum controls. Each momentum filter replaces the original 63-day cap, not appended to it. Minimum structural impulse 10%, anti-parabolic veto, required long-term uptrend, flow, Fibonacci 50–78.6%, max initial stop distance 12%, risk, exit ST ATR(10)×2.75 unchanged. Separate 1,000 paired bootstrap paths each for 21/63/126-session blocks, full history and historical holdout. Reuse paired bootstrap only if daily portfolio return/closed-trade array hashes match. 
## Maximum impulse removal
All 28 pairs have identical replay and bootstrap statistics, including 2017–2026 annual results. Maximum observed impulse in 6,931 broadly prefiltered signal observations = 50%; none >80%. Explanation independent of sample: for L>0, width W and retracement f<=0.786, signal P=L+(1−f)W >= L+0.214W; initial stop below L, so even ignoring ticks stop distance >=0.214W/(L+0.214W). For W/L=.8 this is ~14.62%, exceeding 12% stop cap; W/L cannot exceed .12/(.88*.214)=.6372 under these unchanged rules (ticks tighten further). Thus removing 80% cap alone cannot admit a candidate; other structural filters still apply. No impact on historical CAGR, no reason to claim improvement. Keep original benchmark intact; no-cap variant available for future experiments.
## All momentum configurations
The no-impulse-cap versions exactly match the capped ones, so each row reports both. R:R values are reward/risk magnitude (shown as 1:RR in narrative). Training ends 2022; historical holdout 2023–2026. Median bootstrap CAGR not actual CAGR.
|Horizon|Return cap|Development CAGR %|Full CAGR %|Holdout CAGR %|Full WR %|Full RR|Full DD %|Full trades|Full mean days|Full bootstrap median CAGR 21/63/126 %|Holdout bootstrap median CAGR 21/63/126 %|Full joint/1000 (21)|Holdout joint/1000 (21)|Full paired CAGR change p2.5/med/p97.5 pp (21)|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---|
|21|20%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|30%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|40%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|50%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|60%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|70%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|80%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|90%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|21|100%|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|63|20%|-0.56|1.62|5.03|34.83|2.51|-17.46|89|37|1.61 / 1.63 / 1.09|5 / 5.5 / 6.8|3|154|-10.13 / -3.14 / 1.3|
|63|30%|-0.69|5.24|15.02|36.11|3.49|-17.86|108|36.5|4.99 / 5.17 / 4.47|14.29 / 14.99 / 18.59|127|611|-2.26 / 0.2 / 2.44|
|63|40%|0.59|5.75|14.17|36.13|3.47|-18.55|119|35.7|5.55 / 5.93 / 4.98|13.37 / 14.18 / 17.78|169|578|-1 / 0.74 / 2.01|
|63|50%|1.21|5.64|12.77|35.71|3.38|-20.69|126|34.9|5.31 / 5.86 / 5.18|12.14 / 13.07 / 16.65|166|489|-0.07 / 0.51 / 1.15|
|63|60%|0.73|5.14|12.26|34.59|3.33|-20.69|133|33.7|4.87 / 5.39 / 4.61|11.5 / 12.47 / 16.04|133|460|0 / 0 / 0|
|63|70%|0.41|4.91|12.16|33.82|3.34|-20.7|136|33.5|4.65 / 5.14 / 4.38|11.41 / 12.37 / 15.96|124|457|-0.63 / -0.2 / 0.09|
|63|80%|0.07|4.57|11.86|33.09|3.34|-21.54|139|32.9|4.26 / 4.72 / 4.18|11.09 / 12.16 / 15.75|105|439|-1.36 / -0.54 / -0.02|
|63|90%|-0.09|4.54|12.02|33.1|3.3|-21.53|142|32.6|4.2 / 4.77 / 4.12|11.35 / 12.37 / 16.01|106|446|-1.44 / -0.57 / 0.09|
|63|100%|-0.11|4.64|12.35|33.57|3.25|-21.52|143|32|4.29 / 4.78 / 4.18|11.62 / 12.6 / 16.29|111|466|-1.49 / -0.49 / 0.32|
|None|Off|0.85|4.92|11.43|32.68|3.38|-24.74|153|31.5|4.37 / 4.48 / 3.99|10.58 / 11.66 / 15.26|123|357|-2.35 / -0.46 / 1.86|
|126|20%|-2.33|0.06|3.78|24.44|3.3|-15.85|45|31.3|-0.06 / 0.03 / 0.03|3.48 / 3.9 / 4.95|0|54|-12.97 / -4.94 / 0.55|
|126|30%|-2.5|-0.08|3.72|30.16|2.37|-17.45|63|32.1|-0.21 / -0.18 / -0.17|3.64 / 3.69 / 4.67|0|69|-12.93 / -5.05 / 0.16|
|126|40%|-2.53|0.89|6.32|34.62|2.34|-17.63|78|36|0.83 / 0.8 / 1.03|6.1 / 6.48 / 7.96|0|216|-11.24 / -3.98 / 0.66|
|126|50%|-3.55|-0.35|4.76|31.52|2.13|-23.6|92|34.1|-0.42 / -0.43 / -0.24|4.5 / 5.03 / 6.5|0|142|-12.74 / -5.2 / -0.7|
|126|60%|-3.39|-0.64|3.7|31.78|2.02|-25.85|107|34.8|-0.61 / -0.49 / -0.31|3.73 / 4.13 / 5.68|0|112|-12.62 / -5.44 / -1.22|
|126|70%|-3.11|-0.36|4.01|32.43|2.06|-24.54|111|34.6|-0.38 / -0.21 / -0.05|3.98 / 4.4 / 6.04|0|126|-11.92 / -5.18 / -1.12|
|126|80%|-3.59|-1|3.05|31.09|1.99|-27.39|119|32.9|-1.02 / -0.8 / -0.65|3.1 / 3.62 / 5.08|0|91|-12.73 / -5.84 / -1.72|
|126|90%|-3.6|1.6|10.05|31.4|2.93|-27.44|121|33|1.52 / 1.61 / 1.85|9.01 / 9.68 / 12.94|25|367|-8.01 / -3.4 / -0.22|
|126|100%|-2.01|2.51|9.82|31.2|3.2|-28.09|125|33.1|2.4 / 2.3 / 2.01|8.8 / 9.53 / 12.78|29|343|-6.63 / -2.43 / 0.25|
## Interpretation
63-day horizon dominates full history. 21-day thresholds 20–100% all produce same portfolio as no-momentum control, not an improvement. 126-day variants materially underperform 63-day alternatives on full history. Best full actual CAGR: 63d<40% at 5.75%, WR36.13%, RR3.47, DD−18.55%, 119 trades, average 35.7d and median24d. Full bootstrap medians 5.55/5.93/4.98%; best holdout actual is 63d<30% at 15.02%, but development CAGR −0.69% and full actual 5.24%. Only unique qualifying development-only configuration is 63d<50% (with/without redundant impulse cap): development 1.21%, 34.78% WR, 2.29RR, −14.53% DD, 69 trades; improves full CAGR to 5.64% and holdout 12.77%; full bootstrap medians 5.31/5.86/5.18%. Development screen requires >=20 closed, CAGR>=benchmark+0.25pp, WR>30%, RR>=2, DD no worse, mean hold<=90. 40–50% near-neighbor plateau, exploratory candidate band, not proof that benchmark should be replaced: 50% paired full 95% interval crosses zero (−0.07/+0.51/+1.15pp), 40% also crosses zero (−1/+0.74/+2.01pp). 30% highest holdout bootstrap median 14.29/14.99/18.59% but prior-period weakness. No 10-year actual CAGR>=10%. All families were tested on repeatedly inspected holdout; prospective evaluation still required. 
