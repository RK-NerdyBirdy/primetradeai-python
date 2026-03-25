import argparse
import logging
import os
import sys

from dotenv import load_dotenv
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Trading bot for Binance Futures Testnet (USDT-M)")

    parser.add_argument("--api-key", default=os.environ.get("BINANCE_API_KEY"), help="Binance API key")
    parser.add_argument("--api-secret", default=os.environ.get("BINANCE_API_SECRET"), help="Binance API secret")
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g., BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--order-type", required=True, choices=["MARKET", "LIMIT", "STOP_LIMIT"], help="Order type")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, help="Limit/Stop-Limit order price")
    parser.add_argument("--stop-price", required=False, help="Stop price for STOP_LIMIT")
    parser.add_argument("--testnet", action="store_true", default=True, help="Use Binance futures testnet")
    parser.add_argument("--log-file", default="trading_bot.log", help="Path to log file")

    return parser.parse_args()


def main() -> int:
    load_dotenv()

    args = parse_args()
    setup_logging(args.log_file)
    logger = logging.getLogger(__name__)

    if not args.api_key or not args.api_secret:
        logger.error("API key/secret are required either through flags or BINANCE_API_KEY/BINANCE_API_SECRET")
        print("Error: API key and API secret are required. Set environment variables or pass --api-key and --api-secret.")
        return 2

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)

        price = None
        stop_price = None

        if order_type == "LIMIT":
            price = validate_price(args.price)
        elif order_type == "STOP_LIMIT":
            price = validate_price(args.price)
            stop_price = validate_stop_price(args.stop_price)

    except ValueError as e:
        logger.error("Validation error: %s", e)
        print(f"Invalid input: {e}")
        return 3

    logger.info("Placing order: symbol=%s side=%s type=%s quantity=%s price=%s", symbol, side, order_type, quantity, price)

    try:
        response = place_order(
            api_key=args.api_key,
            api_secret=args.api_secret,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            testnet=args.testnet,
        )

        order_id = response.get("orderId")
        status = response.get("status")
        executed_qty = response.get("executedQty")
        avg_price = response.get("avgPrice") if response.get("avgPrice") is not None else response.get("price")

        print("\n=== Order Summary ===")
        print(f"Symbol: {symbol}")
        print(f"Side: {side}")
        print(f"Type: {order_type}")
        print(f"Quantity: {quantity}")
        if price is not None:
            print(f"Price: {price}")

        print("\n=== Order Response ===")
        print(f"orderId: {order_id}")
        print(f"status: {status}")
        print(f"executedQty: {executed_qty}")
        print(f"avgPrice: {avg_price}")
        print("Full response:")
        print(response)

        print("\nSUCCESS: Order placed and response received.")
        logger.info("Order completed: %s", response)
        return 0

    except Exception as e:
        logger.error("Order placement failed: %s", e, exc_info=True)
        print(f"ERROR: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
