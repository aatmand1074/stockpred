class ProviderError(Exception):
    """Base class for all provider errors."""


class SymbolNotFoundError(ProviderError):
    def __init__(self, symbol: str) -> None:
        super().__init__(f"Symbol '{symbol}' not found")
        self.symbol = symbol


class ProviderUnavailableError(ProviderError):
    """Raised when the upstream data source is unreachable."""


class RateLimitError(ProviderError):
    """Raised when the upstream API rate limit is hit."""
