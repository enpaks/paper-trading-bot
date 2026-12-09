"""
Show how much of a backtest's result went to trading fees.

    python user_data/setup/fee_report.py                 # latest backtest
    python user_data/setup/fee_report.py <results file>  # a specific one

Inside Docker:
    docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/fee_report.py
"""

import sys
from pathlib import Path

from freqtrade.data.btanalysis import get_latest_backtest_filename, load_backtest_data


RESULTS_DIR = Path(__file__).resolve().parent.parent / "backtest_results"


def main() -> int:
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        source = RESULTS_DIR / get_latest_backtest_filename(RESULTS_DIR)

    trades = load_backtest_data(source)
    if trades.empty:
        print(f"No trades in {source.name}.")
        return 0

    entry_fees = trades["amount"] * trades["open_rate"] * trades["fee_open"]
    exit_fees = trades["amount"] * trades["close_rate"] * trades["fee_close"]
    fees = entry_fees + exit_fees
    net = trades["profit_abs"].sum()
    gross = net + fees.sum()

    print(f"Backtest:          {source.name}")
    print(f"Trades:            {len(trades)}")
    print(f"Fee rate per side: {trades['fee_open'].iloc[0]:.2%}")
    print(f"Gross profit:      {gross:,.2f} (before fees)")
    print(f"Fees paid:         {fees.sum():,.2f} (avg {fees.mean():,.2f} per trade)")
    print(f"Net profit:        {net:,.2f} (what the backtest reports)")
    if gross > 0:
        print(f"Fees ate {fees.sum() / gross:.0%} of the gross profit.")
    elif fees.sum() > 0:
        print("The strategy lost money even before fees.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
