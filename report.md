# Report

This report explains design choices, validation, and logs. Export this to **report.pdf** from your editor or a Markdown-to-PDF tool.

## Screenshots ![alt text](<Screenshot 2025-11-09 113359.png>)
- CLI help output
- Example market order response
- bot.log snippet showing a successful order and a handled error

## Design Overview
- Thin HTTP client for Binance Futures (no third-party deps)
- Clear separation of concerns:
  - `binance_client.py`: requests & endpoints
  - `validators.py`: exchange filters & checks
  - `orders/*`: strategies and order placement
  - `cli.py`: presentation and argument parsing

## Validation
- LOT_SIZE → minQty, stepSize
- PRICE_FILTER → tickSize
- NOTIONAL/MIN_NOTIONAL → minimum quote value

## Logging ![alt text](<Screenshot 2025-11-09 113522.png>)
- Structured JSON (timestamp, level, message, context)
- Console + `bot.log` at project root

## Future Improvements
- Websocket user data stream for OCO cancellation
- Leverage/margin setters and position mode toggles
- Post-only TWAP/Limit staggering
