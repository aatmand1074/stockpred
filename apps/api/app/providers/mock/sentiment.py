from __future__ import annotations
import random
from datetime import datetime, timedelta, timezone

from app.providers.base import SentimentProvider
from app.providers.exceptions import SymbolNotFoundError
from app.providers.mock.market import SYMBOLS
from app.schemas.models import DataPointSchema, NewsArticleSchema, SentimentSummarySchema

_MOCK_HEADLINES = [
    ("reports strong quarterly earnings, beating analyst estimates", "Reuters", "positive"),
    ("shares rise on positive analyst upgrade", "Bloomberg", "positive"),
    ("faces regulatory scrutiny over new product launch", "WSJ", "negative"),
    ("announces partnership with major tech firm", "CNBC", "positive"),
    ("stock dips amid broader market sell-off", "MarketWatch", "negative"),
    ("analysts maintain buy rating ahead of earnings", "Barron's", "positive"),
    ("Q3 guidance in line with expectations", "Financial Times", "neutral"),
    ("explores acquisition in cloud services sector", "Reuters", "neutral"),
]


class MockSentimentProvider(SentimentProvider):
    async def get_sentiment(self, symbol: str) -> SentimentSummarySchema:
        sym = symbol.upper()
        if sym not in SYMBOLS:
            raise SymbolNotFoundError(sym)
        rng = random.Random(sym + "sentiment")
        score = round(rng.uniform(0.1, 0.75), 2)
        label: str = "positive" if score > 0.2 else "neutral" if score > -0.2 else "negative"
        now = datetime.now(timezone.utc)
        trend: list[DataPointSchema] = []
        s = score
        for i in range(30, 0, -1):
            dt = now - timedelta(days=i)
            s = round(max(-1.0, min(1.0, s + rng.gauss(0, 0.05))), 2)
            trend.append(DataPointSchema(timestamp=dt, value=s))
        articles: list[NewsArticleSchema] = []
        for idx, (headline_tmpl, source, sent) in enumerate(_MOCK_HEADLINES):
            if sent == "positive":
                art_score = round(rng.uniform(0.3, 0.9), 2)
            elif sent == "negative":
                art_score = round(-rng.uniform(0.3, 0.7), 2)
            else:
                art_score = round(rng.uniform(-0.1, 0.1), 2)
            articles.append(NewsArticleSchema(
                id=f"art-{sym.lower()}-{idx:03d}",
                title=f"{SYMBOLS[sym]['name']} {headline_tmpl}",
                source=source,
                url=f"https://example.com/news/{sym.lower()}-{idx}",
                publishedAt=now - timedelta(hours=idx * 6 + rng.randint(0, 5)),
                sentiment=sent,  # type: ignore[arg-type]
                score=art_score,
            ))
        return SentimentSummarySchema(
            symbol=sym,
            score=score,
            label=label,  # type: ignore[arg-type]
            trend=trend,
            articles=articles,
            updatedAt=now,
        )
