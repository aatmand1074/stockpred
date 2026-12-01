from __future__ import annotations
import math
import random
from datetime import datetime, timedelta, timezone

from app.providers.base import MarketDataProvider
from app.providers.exceptions import SymbolNotFoundError
from app.schemas.models import CandleSchema, QuoteSchema, SearchResultSchema

SYMBOLS: dict[str, dict] = {
    "AAPL":        {"name": "Apple Inc.",               "exchange": "NASDAQ", "currency": "USD", "base_price": 193.42, "vol": 0.012},
    "TSLA":        {"name": "Tesla Inc.",               "exchange": "NASDAQ", "currency": "USD", "base_price": 248.50, "vol": 0.028},
    "MSFT":        {"name": "Microsoft Corporation",   "exchange": "NASDAQ", "currency": "USD", "base_price": 374.10, "vol": 0.011},
    "GOOGL":       {"name": "Alphabet Inc.",            "exchange": "NASDAQ", "currency": "USD", "base_price": 140.25, "vol": 0.014},
    "RELIANCE.NS": {"name": "Reliance Industries Ltd", "exchange": "NSE",    "currency": "INR", "base_price": 2487.60,"vol": 0.015},
    "INFY.NS":     {"name": "Infosys Limited",          "exchange": "NSE",    "currency": "INR", "base_price": 1534.90,"vol": 0.013},
}

RANGE_DAYS = {"1D": 1, "1W": 7, "1M": 30, "6M": 180, "1Y": 252, "5Y": 1260}


class MockMarketDataProvider(MarketDataProvider):
    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]:
        q = query.upper()
        results = []
        for sym, meta in SYMBOLS.items():
            if q in sym or q in meta["name"].upper():
                rng = random.Random(sym)
                daily_pct = rng.uniform(-0.03, 0.03)
                results.append(SearchResultSchema(
                    symbol=sym,
                    name=meta["name"],
                    exchange=meta["exchange"],
                    currency=meta["currency"],
                    price=round(meta["base_price"] * (1 + daily_pct), 2),
                    changePercent=round(daily_pct * 100, 2),
                ))
        return results[:limit]

    async def get_quote(self, symbol: str) -> QuoteSchema:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        meta = SYMBOLS[sym]
        rng = random.Random(sym + str(datetime.now(timezone.utc).date()))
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
        days = RANGE_DAYS.get(range_key, 30)
        rng = random.Random(sym)
        price = meta["base_price"]
        end = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        candles: list[CandleSchema] = []
        for i in range(days, 0, -1):
            dt = end - timedelta(days=i)
            ret = rng.gauss(0, meta["vol"])
            open_ = round(price, 2)
            close = round(price * math.exp(ret), 2)
            high = round(max(open_, close) * (1 + abs(rng.gauss(0, 0.003))), 2)
            low = round(min(open_, close) * (1 - abs(rng.gauss(0, 0.003))), 2)
            volume = rng.randint(20_000_000, 70_000_000)
            candles.append(CandleSchema(timestamp=dt, open=open_, high=high, low=low, close=close, volume=volume))
            price = close
        return candles
