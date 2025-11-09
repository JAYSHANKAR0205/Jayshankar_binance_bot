from ...logger import get_logger
from ...validators import validate_order
from ..limit import place_limit
logger = get_logger()

def grid(client, symbol: str, lower: float, upper: float, levels: int, qty: float, center: float | None = None):
    if levels <= 0:
        raise ValueError("levels must be > 0")
    if upper <= lower:
        raise ValueError("upper must be > lower")
    if center is None:
        pi = client.premium_index(symbol)
        center = float(pi["markPrice"])
    step = (upper - lower) / (2 * levels)
    placed = []
    for i in range(1, levels + 1):
        buy_price = center - i * step
        sell_price = center + i * step
        _, bp = validate_order(client, symbol, qty, buy_price)
        _, sp = validate_order(client, symbol, qty, sell_price)
        if bp and bp >= lower:
            placed.append(place_limit(client, symbol, "BUY", qty, bp))
        if sp and sp <= upper:
            placed.append(place_limit(client, symbol, "SELL", qty, sp))
    logger.info("grid_placed", extra={"context": {"levels": levels, "lower": lower, "upper": upper}})
    return {"orders": placed, "center": center, "step": step}
