from __future__ import annotations
import math
import random
from datetime import datetime, timedelta, timezone

from app.providers.base import ForecastProvider
from app.providers.exceptions import SymbolNotFoundError
from app.providers.mock.market import SYMBOLS
from app.schemas.models import ForecastFactorSchema, ForecastPointSchema, ForecastSchema

DISCLAIMER = "For educational purposes only. Not investment advice. Markets involve risk."


class MockForecastProvider(ForecastProvider):
    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        meta = SYMBOLS[sym]
        rng = random.Random(sym + str(horizon))
        last_close = meta["base_price"] * (1 + rng.uniform(-0.02, 0.02))
        vol = meta["vol"]
        mu = rng.uniform(-0.001, 0.002)
        points: list[ForecastPointSchema] = []
        now = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        for t in range(1, horizon + 1):
            dt = now + timedelta(days=t)
            drift = (mu - 0.5 * vol**2) * t
            # predicted = median (50th percentile), bands are symmetric around drift
            predicted = round(last_close * math.exp(drift), 2)
            lower80 = round(last_close * math.exp(drift - 1.28 * vol * math.sqrt(t)), 2)
            upper80 = round(last_close * math.exp(drift + 1.28 * vol * math.sqrt(t)), 2)
            lower95 = round(last_close * math.exp(drift - 1.96 * vol * math.sqrt(t)), 2)
            upper95 = round(last_close * math.exp(drift + 1.96 * vol * math.sqrt(t)), 2)
            points.append(ForecastPointSchema(
                timestamp=dt, predicted=predicted,
                lower80=lower80, upper80=upper80,
                lower95=lower95, upper95=upper95,
            ))
        factors = [
            ForecastFactorSchema(name="Trend",           direction="bullish", weight=0.35, description="Price is trading above the 50-day SMA with upward slope."),
            ForecastFactorSchema(name="Momentum (RSI)", direction="neutral",  weight=0.20, description="RSI near 54 — in the neutral zone, neither overbought nor oversold."),
            ForecastFactorSchema(name="Volatility",      direction="neutral",  weight=0.20, description=f"Historical 20-day volatility at {round(vol * 100, 1)}%."),
            ForecastFactorSchema(name="Volume",          direction="bullish",  weight=0.15, description="Volume trending above the 20-day moving average."),
            ForecastFactorSchema(name="Sentiment",       direction="bullish",  weight=0.10, description="Recent news sentiment slightly positive."),
        ]
        return ForecastSchema(
            symbol=sym,
            horizon=horizon,  # type: ignore[arg-type]
            generatedAt=datetime.now(timezone.utc),
            model="mock-v1",
            disclaimer=DISCLAIMER,
            points=points,
            factors=factors,
        )
