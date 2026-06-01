"""Input validation helpers."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not value:
        raise ValidationError("Symbol is required.")
    if not value.endswith("USDT"):
        raise ValidationError("Only USDT-M futures symbols are supported, e.g. BTCUSDT.")
    if not value.replace("USDT", "").isalnum():
        raise ValidationError("Symbol must contain only letters/numbers, e.g. BTCUSDT.")
    return value


def normalize_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return value


def normalize_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return value


def parse_positive_decimal(raw_value: str, field_name: str) -> str:
    try:
        value = Decimal(str(raw_value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid number.") from None

    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return format(value.normalize(), "f")


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> dict[str, str]:
    normalized_order_type = normalize_order_type(order_type)
    validated = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_order_type,
        "quantity": parse_positive_decimal(quantity, "Quantity"),
    }

    if normalized_order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        validated["price"] = parse_positive_decimal(price, "Price")
    elif price is not None:
        raise ValidationError("Price should only be provided for LIMIT orders.")

    return validated

