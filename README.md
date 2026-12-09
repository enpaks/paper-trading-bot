# Paper-trading bot

A Freqtrade crypto bot that **paper trades** on live Kraken prices with $1,000 of pretend money. You
watch it in your browser. No real money and no exchange account are involved.

## First-time setup (once)

You need Docker Desktop installed and running. Open a terminal in this folder, then:

1. **Get the bot image**
   ```bash
   docker compose pull
   ```
2. **Create your dashboard login.** It asks for a username and password, and generates the other
   secrets. They're saved in `user_data/config.private.json`, which is never uploaded to GitHub.
   ```bash
   docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/make_private_config.py
   ```
3. **Start the bot**
   ```bash
   docker compose up -d
   ```
4. Open **http://127.0.0.1:8080**, click *Login*, use the same address, and enter your username and
   password.

## Everyday use

| I want to… | Do this |
|---|---|
| See it trading | Open http://127.0.0.1:8080 |
| Stop it | `docker compose down` |
| Start it again | `docker compose up -d` |
| See what it's doing | `docker compose logs -f` (Ctrl+C to stop watching) |
| Try a new strategy | Ask Claude: *"New strategy: …describe the rules…"* Claude writes it, backtests it, logs it in `STRATEGIES.md`, and asks before switching. |
| Switch strategy myself | Change `STRATEGY=` in `.env` to a name from `user_data/strategies/`, then `docker compose up -d` |
| Change money, pairs or trade count | Edit `user_data/config.json` (or ask Claude), then `docker compose up -d` |

Each strategy keeps its own paper account, so switching back and forth never mixes results.

## Backtest data (one-time, slow)

Kraken only gives full history trade-by-trade, so 30 days of BTC and ETH takes **a few hours**. Run
it once (overnight is easiest). After that, rerunning it only fetches what's new.

```bash
docker compose run --rm freqtrade download-data --dl-trades --days 31 --timeframes 5m 15m 1h -c user_data/config.json -c user_data/config.private.json
```

## Fees

The bot assumes Kraken's entry-level fee of **0.80% each way**, so about **1.6% per round trip**. On a
~$330 trade that's about $5.30, and a trade needs to rise ~1.6% just to break even. All reported
profits are after fees. To see how much went to fees after a backtest:

```bash
docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/fee_report.py
```

## Important

- Paper results are **optimistic**: simulated orders fill perfectly, with no slippage. A small paper
  profit can be a real loss.
- The dashboard is only reachable from this computer. Don't change the `127.0.0.1:8080:8080` line
  in `docker-compose.yml`.
