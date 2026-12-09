# Strategy log

One entry per strategy, newest first. Backtests use the same ~3-month Kraken range so they're
comparable, with fees pinned at 0.80% per side. "Market change" is what simply holding the same pairs would have done.

| Date | Strategy | Timeframe | Backtest range | Profit % | Trades | Win % | Max DD % | Fees paid $ | Market change % | Paper result | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | BaselineEmaRsi | 5m | 2026-11-09 → 2026-12-09, BTC/USD only | −25.4% | 52 | 1.9% | 25.4% | 238.31 | −36.1% | running | Loses; fees are 94% of the loss. Beat holding only because BTC crashed |

## BaselineEmaRsi (2026-12-09)

**Rules:** enter when the 12 EMA crosses above the 26 EMA, the price is above the 200 EMA, and RSI(14)
is below 65. Exit when the 12 EMA crosses back below the 26 EMA, or RSI goes above 75. Take profit
from the ROI table at 4% / 2% after 1h / 1% after 2h. Stoploss at 8%.

**Why:** a plain, well-understood trend follower, so every later strategy has something to beat.

**Backtest (BTC/USD only, 30 days, fees 0.80%/side):** $1,000 → $745.92 (−25.4%). 52 trades, 1 win,
41 losses in a row at worst, average trade 1h50m. Fees paid were $238.31 (about $4.58 per trade).
**Before fees it lost only $15.77**, so fees caused about 94% of the loss. BTC itself fell 36.1% over the
same period, so holding would have done worse, but that's down to a falling market, not skill.

**Verdict:** a 5-minute crossover trades too often, for moves too small, to survive Kraken's fees.
Anything that beats it needs fewer, larger trades (a longer timeframe, or exits that let winners run
well past ~1.6%). One-regime caveat: the whole test period was a steep decline.
