# Strategy log

One entry per strategy, newest first. Backtests use the same ~3-month Kraken range so they're
comparable, with fees pinned at 0.80% per side. "Market change" is what simply holding the same pairs would have done.

| Date | Strategy | Timeframe | Backtest range | Profit % | Trades | Win % | Max DD % | Fees paid $ | Market change % | Paper result | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | BaselineEmaRsi | 5m | not yet (data download pending) | | | | | | | not started | Baseline to compare others against |

## BaselineEmaRsi (2026-12-09)

**Rules:** enter when the 12 EMA crosses above the 26 EMA, the price is above the 200 EMA, and RSI(14)
is below 65. Exit when the 12 EMA crosses back below the 26 EMA, or RSI goes above 75. Take profit
from the ROI table at 4% / 2% after 1h / 1% after 2h. Stoploss at 8%.

**Why:** a plain, well-understood trend follower, so every later strategy has something to beat.

**Notes:** the pipeline was checked on 1 day of real Kraken data (it loads and trades). That's far
too little to judge anything.
