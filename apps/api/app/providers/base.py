from __future__ import annotations
from abc import ABC, abstractmethod
from app.schemas.models import (
    SearchResultSchema,
    QuoteSchema,
    CandleSchema,
    ForecastSchema,
    SentimentSummarySchema,
)


class MarketDataProvider(ABC):
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]: ...

    @abstractmethod
    async def get_quote(self, symbol: str) -> QuoteSchema: ...

    @abstractmethod
    async def get_candles(self, symbol: str, range_key: str) -> list[CandleSchema]: ...


class ForecastProvider(ABC):
    @abstractmethod
    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema: ...


class SentimentProvider(ABC):
    @abstractmethod
    async def get_sentiment(self, symbol: str) -> SentimentSummarySchema: ...
