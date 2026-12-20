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
