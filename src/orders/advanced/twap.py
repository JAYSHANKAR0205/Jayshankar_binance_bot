import time
from ...logger import get_logger
from ..market import place_market
logger = get_logger()

def twap(client, symbol: str, side: str, total_qty: float, slices: int, duration: int):
    if slices <= 0:
        raise ValueError("slices must be > 0")
    interval = max(1, duration // slices) if duration > 0 else 1
    qty_each = total_qty / slices
    results = []
    for i in range(slices):
        res = place_market(client, symbol, side, qty_each, reduce_only=False)
        results.append(res)
        if i < slices - 1:
            time.sleep(interval)
    logger.info("twap_done", extra={"context": {"orders": [r.get('orderId') for r in results], "interval": interval}})
    return {"orders": results, "interval": interval}
