from .client import BinanceFuturesClient


def place_order(
    api_key: str,
    api_secret: str,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
    testnet: bool = True,
):
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret, testnet=testnet)
    return client.create_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )
