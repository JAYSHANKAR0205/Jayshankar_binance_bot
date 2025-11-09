from ..logger import get_logger
from ..validators import validate_order
logger = get_logger()

def place_limit(client, symbol: str, side: str, qty: float, price: float, tif: str = "GTC", reduce_only: bool = False):
    q, p = validate_order(client, symbol, qty, price)
    params = {
        "symbol": symbol,
        "side": side.upper(),
        "type": "LIMIT",
        "timeInForce": tif,
        "quantity": q,
        "price": f"{p:.8f}",
        "reduceOnly": str(bool(reduce_only)).lower(),
    }
    res = client.order(**params)
    logger.info("limit_order", extra={"context": {"params": params, "resp": res}})
    return res
