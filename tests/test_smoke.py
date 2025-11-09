# Minimal smoke test for module import structure
def test_imports():
    import src.cli as cli
    import src.binance_client as bc
    import src.validators as v
    import src.orders.market as m
    import src.orders.limit as l
    import src.orders.stop_limit as sl
    import src.orders.advanced.oco as oco
    import src.orders.advanced.twap as twap
    import src.orders.advanced.grid as grid
