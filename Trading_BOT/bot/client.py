import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException, BinanceOrderException

logger = logging.getLogger(__name__)


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True, base_url: str = "https://testnet.binancefuture.com"):
        if not api_key or not api_secret:
            raise ValueError("API key and API secret must be set")

        self.api_key = api_key
        self.api_secret = api_secret

        self.client = Client(api_key, api_secret)
        if testnet:
            self.client.FUTURES_URL = base_url
            self.client.API_URL = base_url

        logger.info("BinanceFuturesClient initialized (testnet=%s).", testnet)

    def create_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None):
        payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders")
            payload["price"] = price
            payload["timeInForce"] = "GTC"

        elif order_type == "STOP_LIMIT":
            if stop_price is None or price is None:
                raise ValueError("stop_price and price are required for STOP_LIMIT orders")
            # Using type STOP for Binance Futures stop-limit order, with explicit stopPrice and price.
            payload["type"] = "STOP"
            payload["stopPrice"] = stop_price
            payload["price"] = price
            payload["timeInForce"] = "GTC"

        logger.info("Sending order request: %s", payload)

        try:
            order_response = self.client.futures_create_order(**payload)
            logger.info("Order response: %s", order_response)
            return order_response

        except BinanceAPIException as e:
            logger.error("Binance API error: %s", e)
            raise
        except BinanceOrderException as e:
            logger.error("Binance order error: %s", e)
            raise
        except BinanceRequestException as e:
            logger.error("Network/request error: %s", e)
            raise
        except Exception as e:
            logger.error("Unexpected error when placing order: %s", e)
            raise
