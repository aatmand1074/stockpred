from __future__ import annotations
from app.providers.factory import create_market_provider
from app.schemas.models import CandleSchema, QuoteSchema
from app.services.cache import candles_cache, quote_cache


class MarketService:
    async def get_quote(self, symbol: str) -> QuoteSchema:
        cached = quote_cache.get(symbol)
        if cached is not None:
            return cached
        quote = await create_market_provider().get_quote(symbol)
        quote_cache.set(symbol, quote)
        return quote

    async def get_history(self, symbol: str, range_key: str) -> list[CandleSchema]:
        key = f"{symbol}:{range_key}"
        cached = candles_cache.get(key)
        if cached is not None:
            return cached
        candles = await create_market_provider().get_candles(symbol, range_key)
        candles_cache.set(key, candles)
        return candles
