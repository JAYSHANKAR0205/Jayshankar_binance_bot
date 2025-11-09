from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from .binance_client import BinanceFuturesClient

@dataclass
class Filters:
    min_qty: float
    max_qty: Optional[float]
    step_size: float
    tick_size: float
    min_notional: Optional[float]

def _parse_filters(info: dict, symbol: str) -> Filters:
    symbols = {s["symbol"]: s for s in info.get("symbols", [])}
    if symbol not in symbols:
        raise ValueError(f"Unknown symbol: {symbol}")
    fs = symbols[symbol]["filters"]
    lot = next(f for f in fs if f["filterType"] == "LOT_SIZE")
    pricef = next(f for f in fs if f["filterType"] == "PRICE_FILTER")
    min_notional = None
    for f in fs:
        if f.get("filterType") in ("NOTIONAL", "MIN_NOTIONAL"):
            min_notional = float(f.get("notional", f.get("minNotional", 0.0)))
    return Filters(
        min_qty=float(lot["minQty"]),
        max_qty=float(lot.get("maxQty", 0)) or None,
        step_size=float(lot["stepSize"]),
        tick_size=float(pricef["tickSize"]),
        min_notional=min_notional,
    )

def round_step(value: float, step: float) -> float:
    # truncate to step (not bankers rounding)
    return ((int(value / step)) * step)

def validate_order(client: BinanceFuturesClient, symbol: str, qty: float, price: float | None):
    info = client.exchange_info()
    f = _parse_filters(info, symbol)
    if qty < f.min_qty:
        raise ValueError(f"qty {qty} < min {f.min_qty}")
    if f.max_qty and qty > f.max_qty:
        raise ValueError(f"qty {qty} > max {f.max_qty}")
    q_adj = max(f.min_qty, round_step(qty, f.step_size))

    if price is not None:
        if price <= 0:
            raise ValueError("price must be > 0")
        p_adj = max(f.tick_size, round_step(price, f.tick_size))
        if f.min_notional and (q_adj * p_adj) < f.min_notional:
            raise ValueError(f"notional {q_adj * p_adj} < minimum {f.min_notional}")
        return q_adj, p_adj
    return q_adj, None
