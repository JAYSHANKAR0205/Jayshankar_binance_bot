import argparse, json, os
from dotenv import load_dotenv
from .binance_client import BinanceFuturesClient
from .orders.market import place_market
from .orders.limit import place_limit
from .orders.stop_limit import place_stop_limit
from .orders.advanced.oco import oco_emulated
from .orders.advanced.twap import twap
from .orders.advanced.grid import grid
from .logger import get_logger

load_dotenv()

logger = get_logger()

def require_keys():
    if not os.getenv("BINANCE_API_KEY") or not os.getenv("BINANCE_API_SECRET"):
        raise SystemExit("Set BINANCE_API_KEY and BINANCE_API_SECRET env vars")

def build_client(args):
    require_keys()
    return BinanceFuturesClient(testnet=args.testnet)

def main():
    ap = argparse.ArgumentParser(description="Binance USDT-M Futures Order Bot")
    ap.add_argument("--testnet", action="store_true", help="Use Binance Futures testnet")
    sub = ap.add_subparsers(dest="cmd", required=True)

    # Market
    m = sub.add_parser("market", help="Place a market order")
    m.add_argument("--symbol", required=True)
    m.add_argument("--side", required=True, choices=["BUY","SELL"])
    m.add_argument("--qty", type=float, required=True)
    m.add_argument("--reduce-only", action="store_true")

    # Limit
    l = sub.add_parser("limit", help="Place a limit order")
    l.add_argument("--symbol", required=True)
    l.add_argument("--side", required=True, choices=["BUY","SELL"])
    l.add_argument("--qty", type=float, required=True)
    l.add_argument("--price", type=float, required=True)
    l.add_argument("--tif", default="GTC", choices=["GTC","IOC","FOK"])
    l.add_argument("--reduce-only", action="store_true")

    # Stop-Limit
    sl = sub.add_parser("stop-limit", help="Place a stop-limit order")
    sl.add_argument("--symbol", required=True)
    sl.add_argument("--side", required=True, choices=["BUY","SELL"])
    sl.add_argument("--qty", type=float, required=True)
    sl.add_argument("--stop", type=float, required=True, help="Trigger stop price")
    sl.add_argument("--price", type=float, required=True, help="Limit price to place")
    sl.add_argument("--tif", default="GTC", choices=["GTC","IOC","FOK"])
    sl.add_argument("--reduce-only", action="store_true")

    # OCO emulated
    o = sub.add_parser("oco", help="Emulated OCO: TP(limit) + SL(stop-market)")
    o.add_argument("--symbol", required=True)
    o.add_argument("--side", required=True, choices=["BUY","SELL"])
    o.add_argument("--qty", type=float, required=True)
    o.add_argument("--tp", type=float, required=True, help="Take-profit limit price")
    o.add_argument("--sl", type=float, required=True, help="Stop-loss trigger price")
    o.add_argument("--poll", type=int, default=3, help="Polling interval seconds")

    # TWAP
    t = sub.add_parser("twap", help="Time-Weighted Average Price slicing")
    t.add_argument("--symbol", required=True)
    t.add_argument("--side", required=True, choices=["BUY","SELL"])
    t.add_argument("--total-qty", type=float, required=True)
    t.add_argument("--slices", type=int, required=True)
    t.add_argument("--duration", type=int, required=True, help="Total seconds across slices")

    # Grid
    g = sub.add_parser("grid", help="Place a simple symmetric grid")
    g.add_argument("--symbol", required=True)
    g.add_argument("--qty", type=float, required=True)
    g.add_argument("--lower", type=float, required=True)
    g.add_argument("--upper", type=float, required=True)
    g.add_argument("--levels", type=int, required=True)
    g.add_argument("--center", type=float, required=False)

    # Cancel
    c = sub.add_parser("cancel", help="Cancel order by ID or client ID")
    c.add_argument("--symbol", required=True)
    c.add_argument("--order-id", type=int)
    c.add_argument("--client-id")

    # Status
    s = sub.add_parser("status", help="Get order status")
    s.add_argument("--symbol", required=True)
    s.add_argument("--order-id", type=int)
    s.add_argument("--client-id")

    args = ap.parse_args()
    client = build_client(args)

    try:
        if args.cmd == "market":
            res = place_market(client, args.symbol, args.side, args.qty, args.reduce_only)
        elif args.cmd == "limit":
            res = place_limit(client, args.symbol, args.side, args.qty, args.price, args.tif, args.reduce_only)
        elif args.cmd == "stop-limit":
            res = place_stop_limit(client, args.symbol, args.side, args.qty, args.stop, args.price, args.tif, args.reduce_only)
        elif args.cmd == "oco":
            res = oco_emulated(client, args.symbol, args.side, args.qty, args.tp, args.sl, args.poll)
        elif args.cmd == "twap":
            res = twap(client, args.symbol, args.side, args.total_qty, args.slices, args.duration)
        elif args.cmd == "grid":
            res = grid(client, args.symbol, args.lower, args.upper, args.levels, args.qty, args.center)
        elif args.cmd == "cancel":
            res = client.cancel_order(args.symbol, orderId=args.order_id, origClientOrderId=args.client_id)
        elif args.cmd == "status":
            res = client.get_order(args.symbol, orderId=args.order_id, origClientOrderId=args.client_id)
        else:
            raise SystemExit("Unknown command")
        print(json.dumps(res, indent=2))
    except Exception as e:
        logger.error("action_error", extra={"context": {"error": str(e), "cmd": args.cmd}})
        raise

if __name__ == "__main__":
    main()
