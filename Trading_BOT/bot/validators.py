import re


def validate_symbol(symbol: str) -> str:
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol must be a non-empty string")

    symbol = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9_]+", symbol):
        raise ValueError("Symbol format invalid; use e.g., BTCUSDT")

    return symbol


def validate_side(side: str) -> str:
    if not side or not isinstance(side, str):
        raise ValueError("Side must be BUY or SELL")

    side_clean = side.strip().upper()
    if side_clean not in {"BUY", "SELL"}:
        raise ValueError("Side must be BUY or SELL")
    return side_clean


def validate_order_type(order_type: str) -> str:
    if not order_type or not isinstance(order_type, str):
        raise ValueError("Order type must be MARKET, LIMIT or STOP_LIMIT")

    order_type_clean = order_type.strip().upper()
    if order_type_clean not in {"MARKET", "LIMIT", "STOP_LIMIT"}:
        raise ValueError("Order type must be MARKET, LIMIT or STOP_LIMIT")
    return order_type_clean


def validate_stop_price(stop_price: str) -> float:
    if stop_price is None:
        raise ValueError("stop-price is required for STOP_LIMIT orders")

    try:
        p = float(stop_price)
    except Exception as e:
        raise ValueError("stop-price must be a number") from e

    if p <= 0:
        raise ValueError("stop-price must be greater than zero")
    return p


def validate_quantity(quantity: str) -> float:
    if quantity is None:
        raise ValueError("Quantity is required")

    try:
        q = float(quantity)
    except Exception as e:
        raise ValueError("Quantity must be a number") from e

    if q <= 0:
        raise ValueError("Quantity must be greater than zero")
    return q


def validate_price(price: str) -> float:
    if price is None:
        raise ValueError("Price is required for LIMIT orders")

    try:
        p = float(price)
    except Exception as e:
        raise ValueError("Price must be a number") from e

    if p <= 0:
        raise ValueError("Price must be greater than zero")
    return p
