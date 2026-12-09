# CLAUDE.md

This file gives Claude Code (claude.ai/code) guidance for working in this project.

## What this project is

A personal **paper-trading** crypto bot built on Freqtrade (`stable` Docker image). The goals are to:

- backtest a strategy on about **30 days** of Kraken history,
- paper trade it on **live Kraken prices** with simulated money (dry-run), and
- watch it in a browser through **FreqUI** at http://127.0.0.1:8080.

**Strategies are swappable.** The owner will describe a strategy in plain English, in this chat or a
new one, and expects Claude to implement, test and deploy it using the workflow below. Later they'll
describe the next one. Expect this to happen many times.

This is not a contribution to Freqtrade itself. Never modify Freqtrade's code. All our work lives in
`user_data/`, `.env`, `docker-compose.yml` and the docs.

## Hard rules

1. **Paper trading only.** `"dry_run": true` stays set in `user_data/config.json`. Never set it to
   `false`, never place real orders, and never ask for exchange API keys. Kraken's market data is
   public, so none are needed. "Trade live" in this project means paper trading on live prices. If
   real-money trading ever comes up, stop and confirm explicitly with the owner first.
2. **No Telegram.** Keep `"telegram": {"enabled": false}`. Don't add Telegram, Discord or webhook
   notifications, and don't ask for bot tokens or chat IDs.
3. **The web UI is the interface.** `api_server` stays enabled so that FreqUI works.
4. **Secrets stay out of git, and out of chat.** The dashboard username, password, `jwt_secret_key`
   and `ws_token` live only in `user_data/config.private.json` (gitignored), which is created by
   `user_data/setup/make_private_config.py`. Never write them into any committed file, `.env`,
   commit messages or docs, and never echo them back in chat.
5. **Don't expose the UI.** The port is mapped as `127.0.0.1:8080:8080`. Never change it to
   `8080:8080` or open it to the network without an explicit, discussed decision (it needs HTTPS and
   a strong password first).

## Layout

```
.env                              # STRATEGY=<active strategy class>   (committed, no secrets)
docker-compose.yml                # bot + FreqUI; per-strategy dry-run DB
STRATEGIES.md                     # log: every strategy tried, its backtest and paper results
README.md                         # owner-facing setup and how-to
user_data/
  config.json                     # all trading settings (committed, no secrets)
  config.private.json             # dashboard login (gitignored; created by the setup script)
  config.private.example.json     # shape of the private file
  setup/make_private_config.py    # interactive: asks for the login, generates the tokens
  strategies/<Name>.py            # one strategy class per file; class name == file name
  data/  logs/  backtest_results/ # gitignored
  tradesv3.dryrun.<Name>.sqlite   # paper trades per strategy (gitignored)
```

Every freqtrade command takes both configs:
`-c user_data/config.json -c user_data/config.private.json`. Schema validation fails without the
private file, because `api_server` requires the login.

## Settings the owner may customize

All of these are in `user_data/config.json` unless noted. Change only what's asked, then restart
(`docker compose up -d`). A changed setting means earlier results aren't comparable, so note it in
`STRATEGIES.md`.

| Setting | Current | Notes |
|---|---|---|
| `dry_run_wallet` | 1000 | Simulated starting USD. |
| `fee` | 0.008 | Fee per side (0.80%), used by backtests **and** dry-run. See "Fees". |
| `max_open_trades` | 3 | |
| `stake_amount` | `"unlimited"` | Splits the wallet evenly across open-trade slots. A number = fixed USD per trade. |
| `exchange.pair_whitelist` | BTC/USD, ETH/USD | Kraken pairs quoted in USD. Check the pair exists. Download data for new pairs before backtesting. |
| timeframe | 5m | Set **per strategy** (`timeframe` in the class), not in config, so that each strategy can choose its own. |
| `minimal_roi`, `stoploss` | per strategy | In the strategy class. |
| Active strategy | `.env` → `STRATEGY=` | See "Switching strategies". |

## Switching strategies (the core workflow)

When the owner describes a new strategy:

1. **Clarify** anything ambiguous that changes the logic, such as the indicators, the entry and exit
   rules, the stoploss, the timeframe, and whether shorting is allowed (it isn't on spot). Don't ask
   about things with sensible defaults; state the defaults you picked.
2. **Implement** `user_data/strategies/<Name>.py`. Use a CamelCase class name that matches the file
   name, `INTERFACE_VERSION = 3`, and a docstring that restates the owner's rules in plain English.
   Never delete or overwrite earlier strategies; they're the history.
3. **Check** it:
   - `list-strategies` shows it as OK.
   - `lookahead-analysis` and `recursive-analysis` find no bias. Fix any bias before going further.
4. **Backtest** on the full downloaded ~30-day range (same `--timerange` as earlier strategies, so
   results are comparable). Report:
   - total profit %, trade count, win rate, max drawdown, average trade duration,
   - **fees paid** in USD and as a share of gross profit (run `user_data/setup/fee_report.py`),
   - **buy-and-hold** of the same pairs over the same range ("Market change" in the output),
   - the comparison against `BaselineEmaRsi` and the previously active strategy.

   Flag weak evidence plainly: fewer than ~30 trades, gains smaller than fees and slippage could eat,
   one-regime periods, or tuned parameters. Paper fills are optimistic (no slippage, no partial
   fills), so treat a thin edge as no edge.
5. **Log** a new entry in `STRATEGIES.md` with the date, the rules summary, the backtest numbers and
   the verdict.
6. **Deploy only when the owner says so.** Ask: "Switch the paper bot to `<Name>`?" Then set
   `STRATEGY=<Name>` in `.env` and run `docker compose up -d`. Each strategy gets its own
   `tradesv3.dryrun.<Name>.sqlite`, so paper results never mix and switching back resumes the old
   paper account.
7. Commit the strategy, `STRATEGIES.md` and `.env` (never the private config), and push.

If Docker isn't available in the current environment (for example in a cloud session), do steps 1–5
with a local `pip install freqtrade` using the same commands with `--userdir user_data`, and leave the
deploy step to the owner's machine. Tell them the exact two lines to run.

## Commands (on the owner's machine, via Docker)

```bash
docker compose pull                      # get/update the Freqtrade stable image
docker compose up -d                     # start or restart the paper bot + FreqUI
docker compose logs -f                   # watch logs (should say dry run / "Dry run is enabled")
docker compose down                      # stop
```

One-off commands (`run --rm` overrides the bot's command):

```bash
docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/make_private_config.py
docker compose run --rm freqtrade download-data --dl-trades --days 31 --timeframes 5m 15m 1h -c user_data/config.json -c user_data/config.private.json
docker compose run --rm freqtrade backtesting --strategy <Name> --timerange <YYYYMMDD-YYYYMMDD> -c user_data/config.json -c user_data/config.private.json
docker compose run --rm freqtrade lookahead-analysis --strategy <Name> --timerange <...> -c user_data/config.json -c user_data/config.private.json
docker compose run --rm freqtrade list-strategies -c user_data/config.json -c user_data/config.private.json
```

## Kraken specifics

- Freqtrade refuses plain candle downloads on Kraken ("Historic klines not available for Kraken").
  History must come from `--dl-trades`, which downloads every trade and builds candles locally.
- **It is slow.** Measured: 1 day of BTC/USD ≈ 257k trades ≈ 6 minutes. So ~30 days for BTC + ETH
  takes a few hours, and is RAM-hungry. Run it once (overnight). After that, rerunning the
  same command only downloads what's new. Build any new timeframe from the stored trades with
  `trades-to-ohlcv` rather than re-downloading.
- Kraken also publishes official trade-history ZIPs (full archive plus quarterly updates). Whether
  Freqtrade's `kraken_csv` importer reads the current file format hasn't been verified. Test it on a
  small file before relying on it.
- Live paper trading needs no history download; the API's recent candles are enough.

## Fees

- `"fee": 0.008` in `config.json` pins the fee at **0.80% per side** (entry and exit each), which is
  Kraken Pro's entry-tier taker rate as announced in July 2026. Freqtrade uses this pinned fee for both
  backtests and dry-run, instead of ccxt's built-in Kraken default (0.26% taker), which is out of date.
  It's deliberately pessimistic: maker fills (0.40%) or higher volume tiers would be cheaper. Only lower
  it if the owner confirms their actual Kraken tier.
- **Round trip ≈ 1.6% of the stake.** A trade has to gain about 1.6% before it makes any money.
  Strategies with small take-profit targets or lots of short trades are mostly paying fees; say so.
- Freqtrade's reported profit is already **net of fees**. `fee_report.py` shows how much went to fees:
  `python user_data/setup/fee_report.py` (inside Docker:
  `docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/fee_report.py`).
  It reads the latest backtest by default, or pass a results file.

## Writing strategies

- Subclass `IStrategy`. Implement `populate_indicators`, `populate_entry_trend` and
  `populate_exit_trend`. Set `timeframe`, `minimal_roi`, `stoploss`, `startup_candle_count`, and
  `can_short = False`.
- Never use future data: no `.shift(-1)`, no centered rolling windows, no whole-dataframe
  min/max/mean.
- Use `talib.abstract as ta` (in the image). Use `IntParameter`/`DecimalParameter` for knobs worth
  tuning later.
- Use timezone-aware datetimes and `pathlib`. Keep the line length at 100. Format with `ruff`.

## Freqtrade internals (reference only; don't edit)

- **Trading loop:** each throttle tick (`process_throttle_secs`), the bot refreshes candles, runs the
  strategy, manages orders, then exits and entries. In dry-run, orders fill against live prices.
- **Config merge order:** JSON files in order, then CLI args, then `FREQTRADE__*` env vars, all
  validated against the schema.
- **FreqUI** is served by the API server inside the container.
- **Resetting a paper account:** stop the bot and delete `user_data/tradesv3.dryrun.<Name>.sqlite`.
