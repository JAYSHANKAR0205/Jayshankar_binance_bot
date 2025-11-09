from ..logger import get_logger
from ..validators import validate_order
logger = get_logger()

def place_market(client, symbol: str, side: str, qty: float, reduce_only: bool = False):
    q, _ = validate_order(client, symbol, qty, None)
    params = {
        "symbol": symbol,
        "side": side.upper(),
        "type": "MARKET",
        "quantity": q,
        "reduceOnly": str(bool(reduce_only)).lower(),
    }
    res = client.order(**params)
    logger.info("market_order", extra={"context": {"params": params, "resp": res}})
    return res
