from __future__ import annotations
import re
from fastapi import APIRouter, HTTPException, Query
from app.services.search import SearchService

router = APIRouter()
_SYMBOL_RE = re.compile(r"^[A-Z0-9. ]{2,50}$", re.IGNORECASE)
_search = SearchService()


@router.get("/search")
async def search_symbols(
    q: str = Query(..., min_length=2, max_length=50),
    limit: int = Query(10, ge=1, le=20),
) -> dict:
    if not _SYMBOL_RE.match(q):
        raise HTTPException(status_code=400, detail={
            "error": {"code": "INVALID_QUERY", "message": "Query contains invalid characters.", "status": 400}
        })
    results = await _search.search(q.strip(), limit)
    return {"results": [r.model_dump() for r in results], "total": len(results)}
