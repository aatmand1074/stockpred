from __future__ import annotations
from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field

Exchange = Literal["NASDAQ", "NYSE", "NSE", "BSE"]
Currency = Literal["USD", "INR"]
Direction = Literal["bullish", "bearish", "neutral"]
SentimentLabel = Literal["positive", "neutral", "negative"]
MarketStatus = Literal["open", "closed", "pre", "post", "delayed"]


class SearchResultSchema(BaseModel):
    symbol: str
    name: str
    exchange: Exchange
    currency: Currency
    price: float
    changePercent: float


class QuoteSchema(BaseModel):
    symbol: str
    name: str
    price: float
    change: float
    changePercent: float
    marketCap: float
    volume: int
    avgVolume: int
    weekHigh52: float
    weekLow52: float
    currency: Currency
    exchange: Exchange
    timestamp: datetime
    marketStatus: MarketStatus


class CandleSchema(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class DataPointSchema(BaseModel):
    timestamp: datetime
    value: float


class MacdPointSchema(BaseModel):
    timestamp: datetime
    macd: float
    signal: float
    histogram: float


class IndicatorSeriesSchema(BaseModel):
    indicator: str
    period: int | None = None
    data: list[DataPointSchema] = []
    macdData: list[MacdPointSchema] | None = None


class SupportResistanceLevelSchema(BaseModel):
    price: float
    type: Literal["support", "resistance"]
    strength: int = Field(ge=1, le=5)


class ForecastPointSchema(BaseModel):
    timestamp: datetime
    predicted: float
    lower80: float
    upper80: float
    lower95: float
    upper95: float


class ForecastFactorSchema(BaseModel):
    name: str
    direction: Direction
    weight: float = Field(ge=0.0, le=1.0)
    description: str


class ForecastSchema(BaseModel):
    symbol: str
    horizon: Literal[1, 7, 30, 90]
    generatedAt: datetime
    model: str
    disclaimer: str
    points: list[ForecastPointSchema]
    factors: list[ForecastFactorSchema]


class NewsArticleSchema(BaseModel):
    id: str
    title: str
    source: str
    url: str
    publishedAt: datetime
    sentiment: SentimentLabel
    score: float = Field(ge=-1.0, le=1.0)


class SentimentSummarySchema(BaseModel):
    symbol: str
    score: float = Field(ge=-1.0, le=1.0)
    label: SentimentLabel
    trend: list[DataPointSchema]
    articles: list[NewsArticleSchema]
    updatedAt: datetime


class ApiErrorSchema(BaseModel):
    code: str
    message: str
    status: int
