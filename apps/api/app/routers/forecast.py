from __future__ import annotations
import re
from fastapi import APIRouter, HTTPException, Query
from app.providers.exceptions import SymbolNotFoundError
from app.services.forecast import ForecastService

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
_VALID_HORIZONS = {1, 7, 30, 90}
_forecast = ForecastService()


@router.get("/forecast/{symbol}")
async def get_forecast(
    symbol: str,
    horizon: int = Query(7),
) -> dict:
    sym = symbol.upper().strip()
    if not _SYMBOL_RE.match(sym):
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_SYMBOL", "message": "Invalid symbol.", "status": 400}})
    if horizon not in _VALID_HORIZONS:
        raise HTTPException(status_code=422, detail={"error": {"code": "INVALID_HORIZON", "message": f"horizon must be one of {sorted(_VALID_HORIZONS)}", "status": 422}})
    try:
        forecast = await _forecast.get_forecast(sym, horizon)
        return forecast.model_dump(mode="json")
    except SymbolNotFoundError as e:
        raise HTTPException(status_code=404, detail={"error": {"code": "SYMBOL_NOT_FOUND", "message": str(e), "status": 404}})
