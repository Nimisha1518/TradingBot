"""Small Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.exceptions import BinanceAPIError

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - keeps env vars usable without python-dotenv
    load_dotenv = None


class BinanceFuturesClient:
    """Client for signed Binance USD-M Futures Testnet order requests."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        base_url: str | None = None,
        timeout: int = 10,
        logger: Any | None = None,
    ) -> None:
        if load_dotenv:
            load_dotenv()

        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = (base_url or os.getenv("BINANCE_BASE_URL") or "https://testnet.binancefuture.com").rstrip("/")
        self.timeout = timeout
        self.logger = logger

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Place a market or limit order, or return a simulated response."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        if dry_run:
            response = self._dry_run_response(params)
            self._log("DRY_RUN_ORDER", params, response)
            return response

        return self._signed_request("POST", "/fapi/v1/order", params)

    def _signed_request(self, method: str, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key or not self.api_secret:
            raise BinanceAPIError(
                "Missing BINANCE_API_KEY or BINANCE_API_SECRET. Set them or use --dry-run."
            )

        request_params = dict(params)
        request_params["timestamp"] = int(time.time() * 1000)
        request_params["recvWindow"] = 5000
        query = urlencode(request_params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        query = f"{query}&signature={signature}"
        url = f"{self.base_url}{endpoint}?{query}"
        headers = {"X-MBX-APIKEY": self.api_key}

        self._log("API_REQUEST", {"method": method, "url": self.base_url + endpoint, "params": self._safe_params(request_params)})

        try:
            response = requests.request(method, url, headers=headers, timeout=self.timeout)
        except requests.RequestException as exc:
            self._log("API_NETWORK_ERROR", {"error": str(exc)})
            raise BinanceAPIError(f"Network error: {exc}") from exc

        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}

        self._log("API_RESPONSE", {"status_code": response.status_code, "payload": payload})

        if response.status_code >= 400:
            message = payload.get("msg", response.text) if isinstance(payload, dict) else response.text
            raise BinanceAPIError(f"Binance API error ({response.status_code}): {message}")

        return payload

    def _dry_run_response(self, params: dict[str, Any]) -> dict[str, Any]:
        now = int(time.time() * 1000)
        order_type = params["type"]
        price = params.get("price", "0")
        return {
            "orderId": int(now % 1_000_000_000),
            "symbol": params["symbol"],
            "status": "FILLED" if order_type == "MARKET" else "NEW",
            "clientOrderId": f"dryRun-{now}",
            "price": price,
            "avgPrice": price if order_type == "LIMIT" else "0.00",
            "origQty": params["quantity"],
            "executedQty": params["quantity"] if order_type == "MARKET" else "0",
            "cumQty": params["quantity"] if order_type == "MARKET" else "0",
            "type": order_type,
            "side": params["side"],
            "timeInForce": params.get("timeInForce", "GTC" if order_type == "LIMIT" else ""),
            "updateTime": now,
            "dryRun": True,
        }

    def _safe_params(self, params: dict[str, Any]) -> dict[str, Any]:
        return {key: value for key, value in params.items() if key != "signature"}

    def _log(self, event: str, request: dict[str, Any], response: dict[str, Any] | None = None) -> None:
        if not self.logger:
            return
        data = {"event": event, "request": request}
        if response is not None:
            data["response"] = response
        self.logger.info(json.dumps(data, sort_keys=True))
