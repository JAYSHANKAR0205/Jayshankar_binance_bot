# Binance USDT-M Futures Order Bot (CLI)

A clean, testable project that supports Market orders and Limit orders (mandatory) plus advanced (bonus) features:
Stop-Limit, OCO(emulated), TWAP, and Grid — with strict validation and structured logging.

> Start on testnet first. Never run new code on mainnet without understanding the risks.

## Features
- Market & Limit orders
- Stop-Limit (trigger → places a limit order)
- OCO (client-side emulation on USDT-M Futures: TP + SL; cancel sibling on first fill)
- TWAP (slice a large order across time)
- Grid (symmetric buy-low/sell-high placement)
- Validation using exchange filters (LOT_SIZE, PRICE_FILTER, NOTIONAL/MIN_NOTIONAL when present)
- Structured JSON logs to `bot.log` and console
- No third-party deps

## Quick Start

### 1) Set API keys (use testnet first)
```bash
export BINANCE_API_KEY=your_key
export BINANCE_API_SECRET=your_secret
```

### 2) Install Python 3.10+ and run commands
```bash
# Market buy
python src/cli.py --testnet market --symbol BTCUSDT --side BUY --qty 0.01

# Limit sell
python src/cli.py --testnet limit --symbol BTCUSDT --side SELL --qty 0.01 --price 75000

# Stop-Limit
python src/cli.py --testnet stop-limit --symbol BTCUSDT --side SELL --qty 0.01 --stop 69000 --price 68950

# OCO (emulated)
python src/cli.py --testnet oco --symbol BTCUSDT --side SELL --qty 0.01 --tp 76000 --sl 69000 --poll 3

# TWAP: buy total 0.5 BTC in 10 slices over 30 minutes
python src/cli.py --testnet twap --symbol BTCUSDT --side BUY --total-qty 0.5 --slices 10 --duration 1800

# Grid around a range
python src/cli.py --testnet grid --symbol BTCUSDT --qty 0.002 --lower 66000 --upper 78000 --levels 6 --center 72000

# Cancel & status
python src/cli.py --testnet cancel --symbol BTCUSDT --order-id 123456
python src/cli.py --testnet status --symbol BTCUSDT --order-id 123456
```

## What you may want to change
- `src/logger.py`: log file path, log level
- `src/binance_client.py`: default host selection (testnet/mainnet), timeouts
- `src/validators.py`: rounding precision and additional risk checks (e.g., max notional)
- `src/orders/advanced/oco.py`: polling interval & user data stream (websocket) integration
- `src/orders/advanced/twap.py`: slice sizing logic (e.g., randomization) and post-only strategy
- `src/orders/advanced/grid.py`: step sizing and auto-reseeding behavior (currently single placement)
- `src/cli.py`: add leverage, margin type, position mode setters

## Structure
```
[project_root]/
├── src/
│   ├── cli.py                 # CLI entry point
│   ├── binance_client.py      # HTTP + signed requests
│   ├── validators.py          # symbol/qty/price checks
│   ├── logger.py              # JSON logger
│   └── orders/
│       ├── market.py
│       ├── limit.py
│       ├── stop_limit.py
│       └── advanced/
│           ├── oco.py
│           ├── twap.py
│           └── grid.py
├── bot.log                    # runtime logs (created automatically)
├── README.md
├── report.md                  # write-up; export to PDF as report.pdf
└── tests/
    └── test_smoke.py
```

## Notes
- USDT-M Futures do not expose Spot-style OCO directly. We emulate OCO via TP (LIMIT, reduceOnly) + SL (STOP_MARKET, reduceOnly) and cancel the sibling on first fill.
- For production, switch from polling to user data streams (websocket) to react instantly to fills.
- Always validate on testnet first.
