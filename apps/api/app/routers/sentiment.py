from __future__ import annotations
import re
from fastapi import APIRouter, HTTPException
from app.providers.exceptions import SymbolNotFoundError
from app.services.sentiment import SentimentService

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
_sentiment = SentimentService()


@router.get("/sentiment/{symbol}")
async def get_sentiment(symbol: str) -> dict:
    sym = symbol.upper().strip()
    if not _SYMBOL_RE.match(sym):
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_SYMBOL", "message": "Invalid symbol.", "status": 400}})
    try:
        result = await _sentiment.get_sentiment(sym)
        return result.model_dump(mode="json")
    except SymbolNotFoundError as e:
        raise HTTPException(status_code=404, detail={"error": {"code": "SYMBOL_NOT_FOUND", "message": str(e), "status": 404}})
