from __future__ import annotations
from functools import lru_cache
from app.config import get_settings
from app.providers.base import ForecastProvider, MarketDataProvider, SentimentProvider
from app.providers.mock.market import MockMarketDataProvider
from app.providers.mock.sentiment import MockSentimentProvider


@lru_cache
def create_market_provider() -> MarketDataProvider:
    settings = get_settings()
    if settings.DATA_SOURCE == "live":
        from app.providers.live.alpha_vantage import AlphaVantageProvider
        return AlphaVantageProvider(api_key=settings.ALPHA_VANTAGE_KEY)
    return MockMarketDataProvider()


@lru_cache
def create_forecast_provider() -> ForecastProvider:
    from app.providers.ml.forecast import MLForecastProvider
    return MLForecastProvider(create_market_provider())


@lru_cache
def create_sentiment_provider() -> SentimentProvider:
    settings = get_settings()
    if settings.NEWS_API_KEY:
        from app.providers.live.newsapi import NewsApiSentimentProvider
        return NewsApiSentimentProvider(settings.NEWS_API_KEY, create_market_provider())
    return MockSentimentProvider()
