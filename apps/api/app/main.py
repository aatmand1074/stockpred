from __future__ import annotations
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.config import get_settings
from app.providers.exceptions import ProviderUnavailableError, RateLimitError
from app.db import init_db
from app.routers import auth, watchlist, candles, forecast, indicators, quotes, search, sentiment

settings = get_settings()

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])

app = FastAPI(
    title="StockPred API",
    description="Stock prediction and analysis API — For educational purposes only.",
    version="0.1.0",
    docs_url="/api/v1/docs",
    openapi_url="/api/v1/openapi.json",
)
init_db()

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


@app.exception_handler(RateLimitError)
async def upstream_rate_limit_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    return JSONResponse(status_code=429, content={
        "error": {"code": "UPSTREAM_RATE_LIMIT", "message": str(exc), "status": 429}
    })


@app.exception_handler(ProviderUnavailableError)
async def provider_unavailable_handler(request: Request, exc: ProviderUnavailableError) -> JSONResponse:
    return JSONResponse(status_code=503, content={
        "error": {"code": "PROVIDER_UNAVAILABLE", "message": "Upstream data source is unavailable", "status": 503}
    })


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=600,
)

PREFIX = "/api/v1"
app.include_router(search.router,     prefix=PREFIX, tags=["search"])
app.include_router(quotes.router,     prefix=PREFIX, tags=["quotes"])
app.include_router(candles.router,    prefix=PREFIX, tags=["candles"])
app.include_router(indicators.router, prefix=PREFIX, tags=["indicators"])
app.include_router(forecast.router,   prefix=PREFIX, tags=["forecast"])
app.include_router(sentiment.router,  prefix=PREFIX, tags=["sentiment"])
app.include_router(auth.router,       prefix=PREFIX, tags=["auth"])
app.include_router(watchlist.router,  prefix=PREFIX, tags=["watchlist"])


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "data_source": settings.DATA_SOURCE}
