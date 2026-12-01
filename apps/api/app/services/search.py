from __future__ import annotations
from app.providers.factory import create_market_provider
from app.schemas.models import SearchResultSchema
from app.services.cache import search_cache


class SearchService:
    async def search(self, query: str, limit: int = 10) -> list[SearchResultSchema]:
        key = f"{query.lower()}:{limit}"
        cached = search_cache.get(key)
        if cached is not None:
            return cached
        results = await create_market_provider().search(query, limit)
        search_cache.set(key, results)
        return results
