"""Custom exceptions for the trading bot."""


class TradingBotError(Exception):
    """Base exception for trading bot failures."""


class ValidationError(TradingBotError):
    """Raised when command input is invalid."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an error response."""

