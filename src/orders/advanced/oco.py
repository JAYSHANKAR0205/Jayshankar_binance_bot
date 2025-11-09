import time
from ...logger import get_logger
from ...validators import validate_order
logger = get_logger()

def oco_emulated(client, symbol: str, side: str, qty: float, tp: float, sl: float, poll: int = 3):
    q, tp_p = validate_order(client, symbol, qty, tp)
    _, sl_p = validate_order(client, symbol, qty, sl)

    tp_order = client.order(
        symbol=symbol, side=side.upper(), type="LIMIT", timeInForce="GTC",
        quantity=q, price=f"{tp_p:.8f}", reduceOnly="true"
    )
    sl_order = client.order(
        symbol=symbol, side=side.upper(), type="STOP_MARKET",
        stopPrice=f"{sl_p:.8f}", workingType="MARK_PRICE",
        reduceOnly="true", quantity=q
    )
    logger.info("oco_created", extra={"context": {"tp": tp_order, "sl": sl_order}})

    tp_id = tp_order.get("orderId"); sl_id = sl_order.get("orderId")
    filled = None; sibling = None

    while True:
        time.sleep(max(1, poll))
        tps = client.get_order(symbol, orderId=tp_id)
        sls = client.get_order(symbol, orderId=sl_id)
        if tps.get("status") == "FILLED":
            filled, sibling = tps, sls; break
        if sls.get("status") == "FILLED":
            filled, sibling = sls, tps; break
        if tps.get("status") in ("CANCELED","EXPIRED") or sls.get("status") in ("CANCELED","EXPIRED"):
            break

    if filled and sibling and sibling.get("status") not in ("CANCELED","EXPIRED","FILLED"):
        try:
            client.cancel_order(symbol, orderId=sibling.get("orderId"))
        except Exception as e:
            logger.error("oco_cancel_error", extra={"context": {"error": str(e)}})

    logger.info("oco_result", extra={"context": {"filled": filled}})
    return {"tp": tp_order, "sl": sl_order, "filled": filled}
