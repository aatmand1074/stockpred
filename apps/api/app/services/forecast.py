from __future__ import annotations
from app.providers.factory import create_forecast_provider
from app.schemas.models import ForecastSchema
from app.services.cache import forecast_cache


class ForecastService:
    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema:
        key = f"{symbol}:{horizon}"
        cached = forecast_cache.get(key)
        if cached is not None:
            return cached
        forecast = await create_forecast_provider().get_forecast(symbol, horizon)
        forecast_cache.set(key, forecast)
        return forecast
