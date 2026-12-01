from __future__ import annotations

from datetime import datetime, timezone

import httpx

from app.providers.base import MarketDataProvider
from app.providers.exceptions import (
    ProviderUnavailableError,
    RateLimitError,
    SymbolNotFoundError,
)
from app.schemas.models import CandleSchema, QuoteSchema, SearchResultSchema

BASE_URL = "https://www.alphavantage.co/query"

RANGE_DAYS = {"1D": 1, "1W": 7, "1M": 30, "6M": 180, "1Y": 252, "5Y": 1260}

# Alpha Vantage region/exchange strings → our Exchange literal
_EXCHANGE_MAP = {
    "NASDAQ": "NASDAQ",
    "NYSE": "NYSE",
    "NSE": "NSE",
    "BSE": "BSE",
}


def _exchange_for(symbol: str, raw: str | None = None) -> str:
    if raw:
        upper = raw.upper()
        for key, value in _EXCHANGE_MAP.items():
            if key in upper:
                return value
    if symbol.endswith(".NS"):
        return "NSE"
    if symbol.endswith(".BO") or symbol.endswith(".BS"):
        return "BSE"
    return "NASDAQ"


def _currency_for(symbol: str) -> str:
    return "INR" if _exchange_for(symbol) in ("NSE", "BSE") else "USD"


class AlphaVantageProvider(MarketDataProvider):
    """MarketDataProvider backed by the Alpha Vantage REST API.

    Free tier: 25 requests/day, 5 requests/minute — rely on the service-layer
    TTL caches to stay under these limits.
    """

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("ALPHA_VANTAGE_KEY is required when DATA_SOURCE=live")
        self.api_key = api_key
        # one client per provider: reuses connections instead of a TLS handshake per call
        self._client = httpx.AsyncClient(timeout=10.0)

    async def _request(self, params: dict) -> dict:
        params = {**params, "apikey": self.api_key}
        try:
            resp = await self._client.get(BASE_URL, params=params)
        except httpx.HTTPError as e:
            raise ProviderUnavailableError(f"Alpha Vantage unreachable: {e}") from e
        if resp.status_code == 429:
            raise RateLimitError("Alpha Vantage rate limit exceeded")
        if resp.status_code != 200:
            raise ProviderUnavailableError(f"Alpha Vantage returned HTTP {resp.status_code}")
        data = resp.json()
        # Alpha Vantage signals throttling/errors inside a 200 body
        if "Note" in data or "Information" in data:
            raise RateLimitError(data.get("Note") or data.get("Information"))
        if "Error Message" in data:
            raise ProviderUnavailableError(data["Error Message"])
        return data

    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]:
        data = await self._request({"function": "SYMBOL_SEARCH", "keywords": query})
        results: list[SearchResultSchema] = []
        for m in data.get("bestMatches", [])[:limit]:
            symbol = m.get("1. symbol", "")
            if not symbol:
                continue
            results.append(SearchResultSchema(
                symbol=symbol,
                name=m.get("2. name", symbol),
                exchange=_exchange_for(symbol, m.get("4. region")),
                currency="INR" if m.get("8. currency") == "INR" else "USD",
                # SYMBOL_SEARCH carries no price data; quote endpoint fills it on selection
                price=0.0,
                changePercent=0.0,
            ))
        return results

    async def get_quote(self, symbol: str) -> QuoteSchema:
        data = await self._request({"function": "GLOBAL_QUOTE", "symbol": symbol})
        q = data.get("Global Quote") or {}
        if not q or not q.get("05. price"):
            raise SymbolNotFoundError(symbol)

        overview: dict = {}
        try:
            overview = await self._request({"function": "OVERVIEW", "symbol": symbol})
        except (RateLimitError, ProviderUnavailableError):
            pass  # overview enriches but must not break the quote

        price = float(q["05. price"])
        change = float(q.get("09. change", 0.0))
        volume = int(float(q.get("06. volume", 0)))

        def _num(key: str, default: float = 0.0) -> float:
            try:
                return float(overview.get(key, default))
            except (TypeError, ValueError):
                return default

        return QuoteSchema(
            symbol=symbol,
            name=overview.get("Name", symbol),
            price=price,
            change=change,
            changePercent=float(q.get("10. change percent", "0%").rstrip("%") or 0.0),
            marketCap=_num("MarketCapitalization"),
            volume=volume,
            avgVolume=volume,
            weekHigh52=_num("52WeekHigh", price),
            weekLow52=_num("52WeekLow", price),
            currency=_currency_for(symbol),
            exchange=_exchange_for(symbol, overview.get("Exchange")),
            timestamp=datetime.now(timezone.utc),
            marketStatus="delayed",
        )

    async def get_candles(self, symbol: str, range_key: str) -> list[CandleSchema]:
        days = RANGE_DAYS.get(range_key, 30)
        outputsize = "full" if days > 100 else "compact"
        data = await self._request({
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "outputsize": outputsize,
        })
        series = data.get("Time Series (Daily)")
        if not series:
            raise SymbolNotFoundError(symbol)
        candles: list[CandleSchema] = []
        for date_str in sorted(series.keys())[-days:]:
            bar = series[date_str]
            candles.append(CandleSchema(
                timestamp=datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc),
                open=float(bar["1. open"]),
                high=float(bar["2. high"]),
                low=float(bar["3. low"]),
                close=float(bar["4. close"]),
                volume=int(float(bar["5. volume"])),
            ))
        return candles
