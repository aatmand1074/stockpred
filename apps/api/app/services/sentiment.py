from __future__ import annotations
from app.providers.factory import create_sentiment_provider
from app.schemas.models import SentimentSummarySchema
from app.services.cache import sentiment_cache


class SentimentService:
    async def get_sentiment(self, symbol: str) -> SentimentSummarySchema:
        cached = sentiment_cache.get(symbol)
        if cached is not None:
            return cached
        sentiment = await create_sentiment_provider().get_sentiment(symbol)
        sentiment_cache.set(symbol, sentiment)
        return sentiment
