# 05 — Provider Interfaces

## Abstract Base Classes (`apps/api/app/providers/base.py`)

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from app.schemas.models import (
    SearchResultSchema, QuoteSchema, CandleSchema,
    ForecastSchema, SentimentSummarySchema,
)

class MarketDataProvider(ABC):
    """Source of real-time and historical market data."""

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]:
        """Return symbols matching the query string."""
        ...

    @abstractmethod
    async def get_quote(self, symbol: str) -> QuoteSchema:
        """Return the latest quote for a symbol. Raises SymbolNotFoundError if unknown."""
        ...

    @abstractmethod
    async def get_candles(self, symbol: str, range_key: str) -> list[CandleSchema]:
        """Return OHLCV candles for the given time range (e.g. '1M', '1Y')."""
        ...


class ForecastProvider(ABC):
    """Generates price forecasts with confidence intervals."""

    @abstractmethod
    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema:
        """
        Generate a forecast for `horizon` trading days ahead.
        horizon in {1, 7, 30, 90}.
        Always includes disclaimer text in the returned model.
        """
        ...


class SentimentProvider(ABC):
    """Aggregates news and social-media sentiment for a symbol."""

    @abstractmethod
    async def get_sentiment(self, symbol: str) -> SentimentSummarySchema:
        """Return aggregate sentiment score, trend, and sample articles."""
        ...
```

---

## Custom Exceptions (`apps/api/app/providers/exceptions.py`)

```python
class ProviderError(Exception):
    """Base class for all provider errors."""

class SymbolNotFoundError(ProviderError):
    def __init__(self, symbol: str):
        super().__init__(f"Symbol '{symbol}' not found")
        self.symbol = symbol

class ProviderUnavailableError(ProviderError):
    """Raised when the upstream data source is unreachable."""

class RateLimitError(ProviderError):
    """Raised when the upstream API rate limit is hit."""
```

---

## Provider Factory (`apps/api/app/providers/factory.py`)

```python
from app.config import get_settings
from app.providers.base import MarketDataProvider, ForecastProvider, SentimentProvider
from app.providers.mock.market import MockMarketDataProvider
from app.providers.mock.forecast import MockForecastProvider
from app.providers.mock.sentiment import MockSentimentProvider

def create_market_provider() -> MarketDataProvider:
    settings = get_settings()
    if settings.DATA_SOURCE == "live":
        from app.providers.live.alpha_vantage import AlphaVantageProvider
        return AlphaVantageProvider(api_key=settings.ALPHA_VANTAGE_KEY)
    return MockMarketDataProvider()

def create_forecast_provider() -> ForecastProvider:
    settings = get_settings()
    if settings.DATA_SOURCE == "live":
        from app.providers.live.ml_service import MLForecastProvider
        return MLForecastProvider(endpoint=settings.ML_SERVICE_URL)
    return MockForecastProvider()

def create_sentiment_provider() -> SentimentProvider:
    settings = get_settings()
    if settings.DATA_SOURCE == "live":
        from app.providers.live.news_api import NewsApiSentimentProvider
        return NewsApiSentimentProvider(api_key=settings.NEWS_API_KEY)
    return MockSentimentProvider()
```

---

## Mock Implementations

### `MockMarketDataProvider` (`apps/api/app/providers/mock/market.py`)

```python
import random
import math
from datetime import datetime, timedelta, timezone
from app.providers.base import MarketDataProvider
from app.providers.exceptions import SymbolNotFoundError
from app.schemas.models import SearchResultSchema, QuoteSchema, CandleSchema

SYMBOLS = {
    "AAPL":        {"name": "Apple Inc.",              "exchange": "NASDAQ", "currency": "USD", "base_price": 193.42, "volatility": 0.012},
    "TSLA":        {"name": "Tesla Inc.",              "exchange": "NASDAQ", "currency": "USD", "base_price": 248.50, "volatility": 0.028},
    "MSFT":        {"name": "Microsoft Corporation",  "exchange": "NASDAQ", "currency": "USD", "base_price": 374.10, "volatility": 0.011},
    "GOOGL":       {"name": "Alphabet Inc.",           "exchange": "NASDAQ", "currency": "USD", "base_price": 140.25, "volatility": 0.014},
    "RELIANCE.NS": {"name": "Reliance Industries Ltd","exchange": "NSE",    "currency": "INR", "base_price": 2487.60,"volatility": 0.015},
    "INFY.NS":     {"name": "Infosys Limited",         "exchange": "NSE",    "currency": "INR", "base_price": 1534.90,"volatility": 0.013},
}

class MockMarketDataProvider(MarketDataProvider):
    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]:
        q = query.upper()
        results = []
        for sym, meta in SYMBOLS.items():
            if q in sym or q in meta["name"].upper():
                rng = random.Random(hash(sym))
                daily_change = rng.uniform(-0.03, 0.03)
                results.append(SearchResultSchema(
                    symbol=sym,
                    name=meta["name"],
                    exchange=meta["exchange"],
                    currency=meta["currency"],
                    price=round(meta["base_price"] * (1 + daily_change), 2),
                    changePercent=round(daily_change * 100, 2),
                ))
        return results[:limit]

    async def get_quote(self, symbol: str) -> QuoteSchema:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        meta = SYMBOLS[sym]
        rng = random.Random(hash(sym + str(datetime.now(timezone.utc).date())))
        price = round(meta["base_price"] * (1 + rng.uniform(-0.03, 0.03)), 2)
        change = round(price - meta["base_price"], 2)
        return QuoteSchema(
            symbol=sym,
            name=meta["name"],
            price=price,
            change=change,
            changePercent=round(change / meta["base_price"] * 100, 2),
            marketCap=round(price * rng.randint(5_000_000, 20_000_000_000)),
            volume=rng.randint(10_000_000, 80_000_000),
            avgVolume=rng.randint(40_000_000, 60_000_000),
            weekHigh52=round(meta["base_price"] * 1.25, 2),
            weekLow52=round(meta["base_price"] * 0.78, 2),
            currency=meta["currency"],
            exchange=meta["exchange"],
            timestamp=datetime.now(timezone.utc),
            marketStatus="delayed",
        )

    async def get_candles(self, symbol: str, range_key: str) -> list[CandleSchema]:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        meta = SYMBOLS[sym]
        days = {"1D": 1, "1W": 7, "1M": 30, "6M": 180, "1Y": 252, "5Y": 1260}.get(range_key, 30)
        rng = random.Random(hash(sym))
        candles = []
        price = meta["base_price"]
        end = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        for i in range(days, 0, -1):
            dt = end - timedelta(days=i)
            ret = rng.gauss(0, meta["volatility"])
            open_ = round(price, 2)
            close = round(price * math.exp(ret), 2)
            high = round(max(open_, close) * (1 + abs(rng.gauss(0, 0.003))), 2)
            low  = round(min(open_, close) * (1 - abs(rng.gauss(0, 0.003))), 2)
            volume = rng.randint(20_000_000, 70_000_000)
            candles.append(CandleSchema(timestamp=dt, open=open_, high=high, low=low, close=close, volume=volume))
            price = close
        return candles
```

### `MockForecastProvider` (`apps/api/app/providers/mock/forecast.py`)

```python
import math, random
from datetime import datetime, timedelta, timezone
from app.providers.base import ForecastProvider
from app.providers.exceptions import SymbolNotFoundError
from app.schemas.models import ForecastSchema, ForecastPointSchema, ForecastFactorSchema
from app.providers.mock.market import SYMBOLS

DISCLAIMER = "For educational purposes only. Not investment advice. Markets involve risk."

class MockForecastProvider(ForecastProvider):
    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        meta = SYMBOLS[sym]
        rng = random.Random(hash(sym + str(horizon)))
        last_close = meta["base_price"] * (1 + rng.uniform(-0.02, 0.02))
        vol = meta["volatility"]
        mu = rng.uniform(-0.001, 0.002)   # slight upward drift
        points = []
        now = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        for t in range(1, horizon + 1):
            dt = now + timedelta(days=t)
            # GBM: S_t = S_0 * exp((mu - 0.5*sigma^2)*t + sigma*sqrt(t)*Z)
            drift = (mu - 0.5 * vol**2) * t
            diff  = vol * math.sqrt(t) * rng.gauss(0, 1)
            predicted = round(last_close * math.exp(drift + diff), 2)
            lower80   = round(last_close * math.exp(drift - 1.28 * vol * math.sqrt(t)), 2)
            upper80   = round(last_close * math.exp(drift + 1.28 * vol * math.sqrt(t)), 2)
            lower95   = round(last_close * math.exp(drift - 1.96 * vol * math.sqrt(t)), 2)
            upper95   = round(last_close * math.exp(drift + 1.96 * vol * math.sqrt(t)), 2)
            points.append(ForecastPointSchema(
                timestamp=dt, predicted=predicted,
                lower80=lower80, upper80=upper80,
                lower95=lower95, upper95=upper95,
            ))
        factors = [
            ForecastFactorSchema(name="Trend",           direction="bullish", weight=0.35, description="Price above 50-day SMA with upward slope."),
            ForecastFactorSchema(name="Momentum (RSI)", direction="neutral",  weight=0.20, description="RSI near 54 — neutral zone."),
            ForecastFactorSchema(name="Volatility",      direction="neutral",  weight=0.20, description=f"Historical 20-day volatility at {round(vol*100,1)}%."),
            ForecastFactorSchema(name="Volume",          direction="bullish",  weight=0.15, description="Volume trending above 20-day average."),
            ForecastFactorSchema(name="Sentiment",       direction="bullish",  weight=0.10, description="Recent news sentiment slightly positive."),
        ]
        return ForecastSchema(
            symbol=sym, horizon=horizon,
            generatedAt=datetime.now(timezone.utc),
            model="mock-v1", disclaimer=DISCLAIMER,
            points=points, factors=factors,
        )
```

---

## Checklist for Adding a Real Provider

When implementing a live `MarketDataProvider` (e.g. Alpha Vantage):

- [ ] Create `apps/api/app/providers/live/<provider_name>.py`
- [ ] Subclass `MarketDataProvider` (and/or `ForecastProvider`, `SentimentProvider`)
- [ ] Implement all `@abstractmethod` methods
- [ ] Map provider-specific fields to the shared Pydantic schemas
- [ ] Raise `SymbolNotFoundError` for 404-equivalent responses
- [ ] Raise `RateLimitError` for 429 responses
- [ ] Raise `ProviderUnavailableError` for 5xx / network timeouts
- [ ] Add the provider to `factory.py` under `DATA_SOURCE == "live"`
- [ ] Add required env vars to `.env.example` and `config.py`
- [ ] Run `pytest tests/providers/compliance_test.py --provider=<name>` (compliance test checks all methods return valid schemas)
- [ ] Update `11-roadmap.md` Phase 5 checklist
