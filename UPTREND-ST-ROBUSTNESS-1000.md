# Frozen Supertrend reference, bounded tuning, walk-forward and 1000 paths

> **Benchmark update (20 Dec 2026):** Owner selected ST 2.75 (`st275`) as the frozen research benchmark. See [current benchmark specification](TRADING-BENCHMARK-ST275.md). Earlier benchmark labels and numerical results below are historical; live alert configuration is unchanged.

[Final nested-seed run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50635000384). [Independent-seed sensitivity run](https://github.com/amedenthusiast/data-ihsg/actions/runs/50634726727). Same 905 stocks and 142 KSEI months, 2,413 sessions 2016-12-19–2026-12-18. 9 local candidate profiles (frozen + 8 one-at-a-time changes), plus both older references. Original 100 block-21 paths are exactly first 100 of expanded seed 20122026 sample. Frozen reference first 100 CAGR p5/median/p95 -1.63/9.38/19.82%, full 1000 -2.19/7.47/19.12%. Actual ten-year CAGR 3.72% unchanged; 2023–2026 holdout CAGR 7.33% unchanged. 

## Freeze protocol (research, no live change)
Freeze date 20 Dec 2026. Primary benchmark: strict regular OR hidden RSI divergence, confirmed 5-session pivots, +2/-2 RSI points with latest confirmation <=20 sessions; uptrend, fib 50–78.6%, net3 KSEI flow (local retail falls >=0.10 pp and one granular institutional category rises >=0.10 pp over 3 monthly changes, M+2), mean V/MA50<1 throughout pullback excluding signal, no annual 150% cap but causal 21-session acceleration veto (25% and >2x prior 63-session per-21 pace, OR >40%), 63-session stock momentum cap 60%, annual return >8%, EMA50>EMA200, EMA200 slope>1% in 63 sessions, higher structural low, impulse width 10–80%, ATR/price<12%, price>=0.82 EMA200, median 20-session turnover >=Rp1bn, price>=50, positive traded volume. IHSG veto support breakdown by >1% or pair lower lows and lower highs >1%, pivot confirmed 10 sessions later; weekly 5% and monthly 10% shock veto remain. Next opening entry within +/-3%, fixed structural stop four ticks below anchor, distance 1.5–12%, projected net 2R, 1% equity per trade, max 6 holdings and 25% allocation, 100-share lot; 0.35/0.45% fees and 0.2% slippage each side. Full-position Supertrend ATR(10)x2.5 starts when intraday high hits +1R net cost; stop-first on same-day ambiguity, trailing band ratchets at close effective next session, bearish flip next tradable open, 365-day max when tradable; no partial/fixed TP. Prospective evaluation from next actual exchange session; research log only, no live alteration. Predeclare minimum 30 closed trades and at least 12 months before reassessment; if fewer, wait. Do not tune on prospective data until evaluation closes. ST2.75 retained as separate exploratory shadow candidate not promoted, because prior-train CAGR lower, DD higher, paired delta interval crosses zero. 

## Complete historical and 1000-path holdout results
|Profile|Train CAGR %|Full CAGR %|Full WR %|Full RR|Full DD %|Full closed|Holdout CAGR %|Holdout WR %|Holdout RR|Holdout DD %|21-session CAGR p5/med/p95|Median WR %|Median RR|Joint pass/1000|63-session median CAGR %|126-session median CAGR %|Paired delta p2.5/median/p97.5 pp|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
|fixed_317|-0.48|0.95|36.67|2.62|-6.42|30|3.17|53.33|2.37|-4.12|0.2/ 3.27/ 6.66|54.55|2.37|1|3.63|4.48|-20.19/ -4.08/ 7.45|
|st_523|-3.03|0.02|34.25|2|-31.76|146|4.64|32.86|3.06|-14.1|-3.99/ 4.79/ 15.25|33.33|2.99|153|5.06|6.58|-8.85/ -2.89/ 2.68|
|st_938|1.44|3.72|36.57|2.66|-16.39|134|7.33|37.29|3.21|-11.29|-2.19/ 7.47/ 19.12|37.74|3.15|305|7.91|9.94|0/ 0/ 0|
|st225|0|1.61|37.78|2.07|-17.51|135|4.1|37.29|2.6|-9.42|-4.04/ 4.02/ 13.87|37.57|2.53|120|4.56|6.07|-9.83/ -3.18/ 1.01|
|st275|0.73|5.14|34.59|3.33|-20.69|133|12.26|35.59|4.6|-20.7|-1.42/ 11.5/ 31.95|35.92|4.39|460|12.47|16.04|-2.71/ 3.69/ 18.93|
|activate075|1.91|3.95|40.15|2.4|-15.08|137|7.17|38.33|3.14|-9.86|-1.76/ 7.15/ 19.34|38.69|3.05|285|7.82|9.45|-2.92/ -0.05/ 2.09|
|activate125|0.53|3.04|35.11|2.65|-19.58|131|6.97|39.29|2.89|-13.29|-2.64/ 7.04/ 18.9|39.53|2.84|290|7.72|10.1|-2.35/ -0.3/ 1.42|
|fib55|1.44|3.73|36.57|2.66|-16.09|134|7.37|37.29|3.22|-10.97|-2.17/ 7.48/ 19.28|37.74|3.16|307|7.95|9.97|-0.08/ 0.03/ 0.18|
|fib618|-0.94|2.48|34.65|2.59|-15.11|127|7.92|38.6|3.23|-10.95|-1.58/ 8.08/ 19.71|39.13|3.17|340|8.56|10.54|-0.01/ 0.59/ 1.3|
|vol90|2.23|4.15|36.67|2.88|-15.27|120|7.12|35.29|3.77|-9.79|-2.23/ 7.2/ 18.39|35.19|3.72|281|7.68|9.5|-3.73/ -0.06/ 2.22|
|vol110|1.12|3.41|36.36|2.55|-20.04|143|7.01|37.1|3.1|-12.56|-3.07/ 6.92/ 19.68|37.34|3.06|304|7.57|9.73|-1.93/ -0.42/ 1.59|

## Expanding annual walk-forward 2020–2026
Selection rule before each year: min20 closed on past-only data, train CAGR >= frozen+0.25pp, WR>=max(30%, frozen), RR>=max(2,frozen), DD no worse, mean holding <=90; choose highest CAGR among eligible otherwise frozen. Positions retain entry-specific exit across years, no resetting portfolio. This is reconstructed historical pseudo-out-of-sample rather than untouched holdout because strategy family previously researched. 
|Year|Selected|Prior train CAGR %|Frozen prior CAGR %|Eligible|IHSG yearly return %|Frozen yearly return %|Adaptive yearly return %|
|---|---|---:|---:|---:|---:|---:|---:|
|2020|activate075|3.44|2.16|2|-5.09|-4.25|-3.98|
|2021|activate075|1.55|0.53|2|10.08|15.87|11.05|
|2022|vol90|3.81|3.37|1|4.09|-7.54|-5.49|
|2023|vol90|2.23|1.44|1|6.16|1.74|-2.35|
|2024|st_938|1.49|1.49|0|-2.65|-3.65|-3.76|
|2025|vol90|1.16|0.83|1|22.13|34|34.7|
|2026|vol90|4.42|4.05|1|-39.96|0.73|1.61|

|Approach|CAGR %|WR %|RR|Max DD %|Trades|21-block median CAGR|63-block median|126-block median|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Frozen|4.48|35.78|2.77|-16.22|109|4.4|4.88|5.38|
|Adaptive|3.79|35.92|2.71|-17.59|103|3.83|3.91|4.42|

Conclusion: frozen benchmark more robust than yearly tuning on continuous historical replay. ST2.75 is interesting (holdout 12.26%, 1,000-path median 11.50%, WR35.92%, RR4.39) but worse training (0.73% vs 1.44%), full max DD -20.69% vs -16.39%, holdout DD -20.70% vs -11.29%; paired CAGR delta 95% -2.71/+3.69/+18.93 pp includes zero; avoid choosing from repeatedly viewed holdout. Frozen median CAGR 7.47/7.91/9.94% at 21/63/126 blocks; no guarantee of future performance. Missing June 2017, 135 ticker histories excluded, historical fundamental/individual ownership incomplete, no dividend credit, adjusted prices/ticks, assumed costs. Bootstrap resamples realized portfolio returns and closed-R statistics, not synthetic per-stock prices or future probabilities.
