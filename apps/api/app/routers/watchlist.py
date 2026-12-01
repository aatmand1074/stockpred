from __future__ import annotations
import json
import re

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.db import connect
from app.routers.auth import current_user_id

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9.]{1,20}$")
MAX_ITEMS = 50


class WatchlistItemIn(BaseModel):
    symbol: str = Field(max_length=20)
    name: str = Field(max_length=200)
    exchange: str = Field(max_length=20)
    currency: str = Field(max_length=10)
    addedAt: str = Field(max_length=40)
    price: float = 0
    changePercent: float = 0
    sparkline: list[float] = Field(default_factory=list, max_length=500)


def _bad_symbol() -> HTTPException:
    return HTTPException(status_code=400, detail={"error": {"code": "INVALID_SYMBOL", "message": "Invalid symbol.", "status": 400}})


@router.get("/watchlist")
async def list_items(user_id: int = Depends(current_user_id)) -> list[dict]:
    with connect() as conn:
        rows = conn.execute("SELECT item FROM watchlist_items WHERE user_id = ? ORDER BY added_at", (user_id,)).fetchall()
    return [json.loads(r["item"]) for r in rows]


@router.put("/watchlist/{symbol}", status_code=204, response_model=None)
async def add_item(symbol: str, body: WatchlistItemIn, user_id: int = Depends(current_user_id)) -> Response:
    sym = symbol.upper()
    if not _SYMBOL_RE.match(sym) or body.symbol.upper() != sym:
        raise _bad_symbol()
    with connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM watchlist_items WHERE user_id = ? AND symbol != ?", (user_id, sym)).fetchone()[0]
        if count >= MAX_ITEMS:
            raise HTTPException(status_code=422, detail={"error": {"code": "WATCHLIST_FULL", "message": f"Watchlist is limited to {MAX_ITEMS} symbols.", "status": 422}})
        conn.execute(
            "INSERT INTO watchlist_items (user_id, symbol, item) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id, symbol) DO UPDATE SET item = excluded.item",
            (user_id, sym, body.model_dump_json()),
        )
    return Response(status_code=204)


@router.delete("/watchlist/{symbol}", status_code=204, response_model=None)
async def remove_item(symbol: str, user_id: int = Depends(current_user_id)) -> Response:
    sym = symbol.upper()
    if not _SYMBOL_RE.match(sym):
        raise _bad_symbol()
    with connect() as conn:
        conn.execute("DELETE FROM watchlist_items WHERE user_id = ? AND symbol = ?", (user_id, sym))
    return Response(status_code=204)
