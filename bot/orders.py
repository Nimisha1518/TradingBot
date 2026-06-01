"""Order placement service."""

from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_inputs


class OrderService:
    """Coordinates validation and Binance client calls."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        dry_run: bool = False,
    ) -> tuple[dict[str, str], dict[str, Any]]:
        request = validate_order_inputs(symbol, side, order_type, quantity, price)
        response = self.client.place_order(
            symbol=request["symbol"],
            side=request["side"],
            order_type=request["type"],
            quantity=request["quantity"],
            price=request.get("price"),
            dry_run=dry_run,
        )
        return request, response

