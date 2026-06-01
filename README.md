# Binance Futures Testnet Trading Bot

Small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance USD-M Futures Testnet.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet.
- Supports both `BUY` and `SELL`.
- Validates symbol, side, order type, quantity, and limit price.
- Separates CLI, validation, order service, logging, and API client code.
- Logs API requests, responses, dry-run orders, and errors to a log file.
- Includes `--dry-run` mode for safe testing without API keys.

## Setup

```bash
cd trading_bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create Binance Futures Testnet API credentials at:

```text
https://testnet.binancefuture.com
```

Set environment variables in PowerShell:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
$env:BINANCE_BASE_URL="https://testnet.binancefuture.com"
```

## Run Examples

Safe dry-run market order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run --log-file logs/market_order.log
```

Safe dry-run limit order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000 --dry-run --log-file logs/limit_order.log
```

Real testnet market order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Real testnet limit order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

## Output

The CLI prints:

- order request summary
- order response details such as `orderId`, `status`, `executedQty`, and `avgPrice`
- clear success or failure message

## Logs

Default log file:

```text
logs/trading_bot.log
```

This submission also contains sample log files generated in dry-run mode:

```text
logs/market_order.log
logs/limit_order.log
```

## Assumptions

- The bot is built for Binance USD-M Futures Testnet only.
- `LIMIT` orders use `GTC` time in force.
- API credentials are read from environment variables.
- `--dry-run` validates input and logs a realistic simulated response without contacting Binance.

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    market_order.log
    limit_order.log
  cli.py
  README.md
  requirements.txt
  .env.example
```
