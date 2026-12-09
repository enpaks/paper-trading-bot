"""
BaselineEmaRsi: a deliberately simple starting point to measure other strategies against.

Entry: the fast EMA crosses above the slow EMA (trend turning up), the price is above the
200 EMA (longer-term uptrend), and RSI is not overbought.
Exit: the fast EMA crosses back below the slow EMA, or RSI gets overbought.
Risk: an 8% stoploss, plus a small ROI table that takes profit as a trade ages.
"""

import talib.abstract as ta
from freqtrade.strategy import IntParameter, IStrategy
from pandas import DataFrame


class BaselineEmaRsi(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "5m"
    can_short = False

    # Take profit: 4% at any time, 2% after 1 hour, 1% after 2 hours.
    minimal_roi = {"0": 0.04, "60": 0.02, "120": 0.01}
    stoploss = -0.08

    process_only_new_candles = True
    use_exit_signal = True
    exit_profit_only = False

    # Enough history for the 200 EMA to settle.
    startup_candle_count: int = 400

    # Tunable later with hyperopt; defaults are what's used normally.
    ema_fast = IntParameter(5, 25, default=12, space="buy", optimize=True)
    ema_slow = IntParameter(20, 60, default=26, space="buy", optimize=True)
    rsi_entry_max = IntParameter(50, 75, default=65, space="buy", optimize=True)
    rsi_exit = IntParameter(65, 85, default=75, space="sell", optimize=True)

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        for period in set(self.ema_fast.range) | set(self.ema_slow.range):
            dataframe[f"ema_{period}"] = ta.EMA(dataframe, timeperiod=period)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        fast = dataframe[f"ema_{self.ema_fast.value}"]
        slow = dataframe[f"ema_{self.ema_slow.value}"]
        crossed_up = (fast > slow) & (fast.shift(1) <= slow.shift(1))

        dataframe.loc[
            crossed_up
            & (dataframe["close"] > dataframe["ema_200"])
            & (dataframe["rsi"] < self.rsi_entry_max.value)
            & (dataframe["volume"] > 0),
            ["enter_long", "enter_tag"],
        ] = (1, "ema_cross_up")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        fast = dataframe[f"ema_{self.ema_fast.value}"]
        slow = dataframe[f"ema_{self.ema_slow.value}"]
        crossed_down = (fast < slow) & (fast.shift(1) >= slow.shift(1))

        dataframe.loc[crossed_down & (dataframe["volume"] > 0), ["exit_long", "exit_tag"]] = (
            1,
            "ema_cross_down",
        )
        dataframe.loc[
            (dataframe["rsi"] > self.rsi_exit.value) & (dataframe["volume"] > 0),
            ["exit_long", "exit_tag"],
        ] = (1, "rsi_overbought")
        return dataframe
