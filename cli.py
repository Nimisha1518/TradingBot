"""Command-line entry point for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import OrderService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "market", "limit"], help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Limit price, required for LIMIT orders")
    parser.add_argument("--dry-run", action="store_true", help="Validate and simulate without sending an order")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path to log file")
    return parser


def print_order_summary(request: dict[str, str], response: dict[str, Any]) -> None:
    print("\nOrder request summary")
    print("---------------------")
    print(f"Symbol     : {request['symbol']}")
    print(f"Side       : {request['side']}")
    print(f"Type       : {request['type']}")
    print(f"Quantity   : {request['quantity']}")
    if request["type"] == "LIMIT":
        print(f"Price      : {request['price']}")

    print("\nOrder response details")
    print("----------------------")
    print(f"Order ID    : {response.get('orderId', 'N/A')}")
    print(f"Status      : {response.get('status', 'N/A')}")
    print(f"Executed Qty: {response.get('executedQty', response.get('cumQty', 'N/A'))}")
    print(f"Avg Price   : {response.get('avgPrice', 'N/A')}")
    if response.get("dryRun"):
        print("Mode        : DRY RUN")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = setup_logging(args.log_file)
    client = BinanceFuturesClient(logger=logger)
    service = OrderService(client)

    try:
        request, response = service.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            dry_run=args.dry_run,
        )
        print_order_summary(request, response)
        print("\nSuccess: order processed.")
        logger.info(json.dumps({"event": "CLI_SUCCESS", "orderId": response.get("orderId")}, sort_keys=True))
        return 0
    except (ValidationError, BinanceAPIError) as exc:
        print(f"\nFailure: {exc}", file=sys.stderr)
        logger.exception("CLI_FAILURE: %s", exc)
        return 1
    except Exception as exc:
        print(f"\nUnexpected failure: {exc}", file=sys.stderr)
        logger.exception("CLI_UNEXPECTED_FAILURE: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

