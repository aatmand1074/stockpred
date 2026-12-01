"""News sentiment from NewsAPI.org headlines, scored with a finance word lexicon."""
from __future__ import annotations
import hashlib
import re
from collections import defaultdict
from datetime import datetime, timezone

import httpx

from app.providers.base import MarketDataProvider, SentimentProvider
from app.providers.exceptions import ProviderUnavailableError, RateLimitError
from app.schemas.models import DataPointSchema, NewsArticleSchema, SentimentSummarySchema

BASE_URL = "https://newsapi.org/v2/everything"

# shortcut: small hand-made lexicon, upgrade to FinBERT if accuracy matters
POSITIVE = {
    "beat", "beats", "surge", "surges", "soar", "soars", "rally", "rallies", "gain", "gains", "jump", "jumps",
    "record", "growth", "upgrade", "upgraded", "outperform", "strong", "profit", "profits", "bullish", "rise",
    "rises", "boost", "boosts", "expands", "partnership", "approval", "approved", "buy", "raises", "tops",
}
NEGATIVE = {
    "miss", "misses", "plunge", "plunges", "drop", "drops", "fall", "falls", "slump", "slumps", "loss", "losses",
    "downgrade", "downgraded", "underperform", "weak", "lawsuit", "probe", "scrutiny", "bearish", "decline",
    "declines", "cut", "cuts", "layoffs", "recall", "fine", "fined", "sell", "warns", "crash", "investigation",
}
_WORD = re.compile(r"[a-z]+")


def score_text(text: str) -> float:
    words = _WORD.findall(text.lower())
    pos = sum(w in POSITIVE for w in words)
    neg = sum(w in NEGATIVE for w in words)
    return 0.0 if pos + neg == 0 else round((pos - neg) / (pos + neg), 2)


def label_for(score: float) -> str:
    return "positive" if score > 0.2 else "negative" if score < -0.2 else "neutral"


class NewsApiSentimentProvider(SentimentProvider):
    def __init__(self, api_key: str, market: MarketDataProvider) -> None:
        if not api_key:
            raise ValueError("NEWS_API_KEY is required for live sentiment")
        self.api_key = api_key
        self.market = market
        self._client = httpx.AsyncClient(timeout=10.0)

    async def get_sentiment(self, symbol: str) -> SentimentSummarySchema:
        name = (await self.market.get_quote(symbol)).name  # raises SymbolNotFoundError for unknown symbols
        query = f'"{name.split(",")[0].replace(" Inc.", "").replace(" Ltd", "")}"'
        try:
            resp = await self._client.get(BASE_URL, params={
                "q": query, "language": "en", "sortBy": "publishedAt", "pageSize": 50,
            }, headers={"X-Api-Key": self.api_key})
        except httpx.HTTPError as e:
            raise ProviderUnavailableError(f"NewsAPI unreachable: {e}") from e
        if resp.status_code == 429:
            raise RateLimitError("NewsAPI rate limit exceeded")
        if resp.status_code != 200:
            raise ProviderUnavailableError(f"NewsAPI returned HTTP {resp.status_code}")

        articles: list[NewsArticleSchema] = []
        by_day: dict[datetime, list[float]] = defaultdict(list)
        for raw in resp.json().get("articles", []):
            title = raw.get("title") or ""
            if not title or title == "[Removed]":
                continue
            s = score_text(f"{title} {raw.get('description') or ''}")
            published = datetime.fromisoformat(raw["publishedAt"].replace("Z", "+00:00"))
            by_day[published.replace(hour=0, minute=0, second=0, microsecond=0)].append(s)
            articles.append(NewsArticleSchema(
                id=hashlib.sha1((raw.get("url") or title).encode()).hexdigest()[:12],
                title=title, source=(raw.get("source") or {}).get("name") or "Unknown",
                url=raw.get("url") or "", publishedAt=published,
                sentiment=label_for(s), score=s,  # type: ignore[arg-type]
            ))
        overall = round(sum(a.score for a in articles) / len(articles), 2) if articles else 0.0
        trend = [DataPointSchema(timestamp=d, value=round(sum(v) / len(v), 2)) for d, v in sorted(by_day.items())]
        return SentimentSummarySchema(
            symbol=symbol, score=overall, label=label_for(overall),  # type: ignore[arg-type]
            trend=trend, articles=articles[:20], updatedAt=datetime.now(timezone.utc),
        )
