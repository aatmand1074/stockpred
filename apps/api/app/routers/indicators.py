from __future__ import annotations
import re
from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from app.providers.exceptions import SymbolNotFoundError
from app.services.indicators import (
    compute_ema,
    compute_macd,
    compute_rsi,
    compute_sma,
    compute_volume_ma,
    find_support_resistance,
)

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
RangeKey = Literal["1D", "1W", "1M", "6M", "1Y", "5Y"]

_INDICATOR_MAP = {
    "SMA_20": lambda c: compute_sma(c, 20),
    "SMA_50": lambda c: compute_sma(c, 50),
    "SMA_200": lambda c: compute_sma(c, 200),
    "EMA_20": lambda c: compute_ema(c, 20),
    "EMA_50": lambda c: compute_ema(c, 50),
    "RSI_14": lambda c: compute_rsi(c, 14),
    "MACD": lambda c: compute_macd(c),
    "VOLUME_MA": lambda c: compute_volume_ma(c, 20),
}


@router.get("/indicators/{symbol}")
async def get_indicators(
    symbol: str,
    indicators: str = Query("SMA_20,SMA_50,EMA_20,RSI_14,MACD,VOLUME_MA"),
    range: RangeKey = Query("1Y"),
) -> dict:
    sym = symbol.upper().strip()
    if not _SYMBOL_RE.match(sym):
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_SYMBOL", "message": "Invalid symbol.", "status": 400}})
    requested = [i.strip() for i in indicators.split(",")]
    invalid = [i for i in requested if i not in _INDICATOR_MAP]
    if invalid:
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_INDICATOR", "message": f"Unknown indicators: {invalid}", "status": 400}})
    from app.services.market import MarketService
    _market = MarketService()
    try:
        candles = await _market.get_history(sym, range)
    except SymbolNotFoundError as e:
        raise HTTPException(status_code=404, detail={"error": {"code": "SYMBOL_NOT_FOUND", "message": str(e), "status": 404}})
    series = []
    for ind_key in requested:
        result = _INDICATOR_MAP[ind_key](candles)
        series.append(result.model_dump(mode="json", exclude_none=True))
    support_resistance = find_support_resistance(candles)
    return {
        "symbol": sym,
        "series": series,
        "supportResistance": [sr.model_dump() for sr in support_resistance],
    }
