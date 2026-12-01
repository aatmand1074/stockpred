from __future__ import annotations
import re
from fastapi import APIRouter, HTTPException
from app.providers.exceptions import SymbolNotFoundError
from app.services.market import MarketService

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
_market = MarketService()


def _validate_symbol(symbol: str) -> str:
    s = symbol.upper().strip()
    if not _SYMBOL_RE.match(s):
        raise HTTPException(status_code=400, detail={
            "error": {"code": "INVALID_SYMBOL", "message": "Symbol must be 1–20 uppercase letters, digits, or '.'", "status": 400}
        })
    return s


@router.get("/quotes/{symbol}")
async def get_quote(symbol: str) -> dict:
    sym = _validate_symbol(symbol)
    try:
        quote = await _market.get_quote(sym)
        return quote.model_dump(mode="json")
    except SymbolNotFoundError as e:
        raise HTTPException(status_code=404, detail={
            "error": {"code": "SYMBOL_NOT_FOUND", "message": str(e), "status": 404}
        })
