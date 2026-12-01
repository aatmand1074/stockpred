from __future__ import annotations
import re
from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from app.providers.exceptions import SymbolNotFoundError
from app.services.market import MarketService

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
RangeKey = Literal["1D", "1W", "1M", "6M", "1Y", "5Y"]
_market = MarketService()


@router.get("/candles/{symbol}")
async def get_candles(
    symbol: str,
    range: RangeKey = Query("1M"),
) -> dict:
    sym = symbol.upper().strip()
    if not _SYMBOL_RE.match(sym):
        raise HTTPException(status_code=400, detail={
            "error": {"code": "INVALID_SYMBOL", "message": "Invalid symbol format.", "status": 400}
        })
    try:
        candles = await _market.get_history(sym, range)
        return {"symbol": sym, "range": range, "candles": [c.model_dump(mode="json") for c in candles]}
    except SymbolNotFoundError as e:
        raise HTTPException(status_code=404, detail={
            "error": {"code": "SYMBOL_NOT_FOUND", "message": str(e), "status": 404}
        })


@router.get("/history/{symbol}")
async def get_history(
    symbol: str,
    range: RangeKey = Query("1M"),
) -> dict:
    return await get_candles(symbol, range)
