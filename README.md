# Binance Futures Testnet Trading Bot (USDT-M)

A simplified Python trading bot for Binance Futures Testnet. This project supports MARKET and LIMIT orders with BUY/SELL sides, CLI input validation, structured code, logging, and robust error handling.

## Project Structure

- `bot/`
  - `client.py`: Binance API wrapper for futures create order using python-binance.
  - `orders.py`: Order placement logic.
  - `validators.py`: CLI input validation functions.
  - `logging_config.py`: Rotating file-based logger.
- `cli.py`: CLI entry-point.
- `requirements.txt`: Dependencies.
- `trading_bot.log`: output log file (created at runtime).

## Setup

1. Clone or copy repository to your machine.
2. Set up virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\activate    # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Prepare Binance Futures Testnet credentials:

- Create testnet account: https://testnet.binancefuture.com
- Get API key / secret from testnet dashboard.
- Set environment variables:

```bash
export BINANCE_API_KEY="your_key"
export BINANCE_API_SECRET="your_secret"
# Windows PowerShell
$env:BINANCE_API_KEY="your_key"
$env:BINANCE_API_SECRET="your_secret"
```

Or create a `.env` in project root and use `.env.example` as template:

```bash
copy .env.example .env
# edit .env with your API key and secret
```

## Run Examples

### MARKET order example

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### LIMIT order example

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 30000
```

### STOP_LIMIT order example

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type STOP_LIMIT --quantity 0.001 --price 30500 --stop-price 30300
```

### Use explicit credentials

```bash
python cli.py --api-key <KEY> --api-secret <SECRET> --symbol ETHUSDT --side BUY --order-type MARKET --quantity 0.01
```

## What is logged

- In `trading_bot.log`:
  - request payload,
  - order response,
  - errors, including exception trace.

## Validation and error handling

- `symbol`: non-empty alphanumeric uppercase.
- `side`: BUY or SELL.
- `order_type`: MARKET or LIMIT.
- `quantity`: positive float.
- `price`: positive float for LIMIT.

## Assumptions

- Tested on Binance Futures Testnet.
- `python-binance` futures endpoint supports `futures_create_order`.
- Order placement may fail on invalid market data or insufficient balance.

## Bonus ideas implemented as next step

- CLI usability is clean and includes required validation.
- Support for adding STOP_LIMIT/GRID etc is easily extensible from `bot/client.py`.

## Required logs

Please generate two test orders in your own environment and attach the `trading_bot.log` produced:

- one MARKET
- one LIMIT
