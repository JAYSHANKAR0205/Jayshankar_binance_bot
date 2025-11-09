from ..logger import get_logger
from ..validators import validate_order
logger = get_logger()

def place_stop_limit(client, symbol: str, side: str, qty: float, stop: float, limit_price: float, tif: str = "GTC", reduce_only: bool = False):
    q, stop_p = validate_order(client, symbol, qty, stop)
    _, limit_p = validate_order(client, symbol, qty, limit_price)

    params = {
        "symbol": symbol,
        "side": side.upper(),
        "type": "STOP",
        "timeInForce": tif,
        "quantity": q,
        "price": f"{limit_p:.8f}",
        "stopPrice": f"{stop_p:.8f}",
        "workingType": "MARK_PRICE",
        "reduceOnly": str(bool(reduce_only)).lower(),
    }
    res = client.order(**params)
    logger.info("stop_limit_order", extra={"context": {"params": params, "resp": res}})
    return res
