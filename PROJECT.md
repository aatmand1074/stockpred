# StockPred — Project Overview

## What we are doing
A stock research dashboard: search a symbol, see its price chart, technical indicators, a price forecast with confidence bands, and a news-sentiment score. It runs fully on deterministic mock data by default and can switch to live Alpha Vantage data. Forecasts are informational only (disclaimer shown on every page).

## Structure
| Path | What |
|---|---|
| `apps/web` | Next.js 15 (App Router) + Tailwind + TanStack Query + Zustand + lightweight-charts |
| `apps/api` | FastAPI + Pydantic v2 (provider pattern: mock / live) |
| `packages/types` | Shared TypeScript types |
| `docs/` | Architecture, API, security, testing docs, roadmap (`11-roadmap.md`), diagram (`12-graphify-diagram.md`) |

## Features
**Backend**
- Endpoints: `/health`, search, quote, candles (ranges), history, indicators (SMA, EMA, RSI, MACD, volume MA), forecast (1d/7d/30d/90d with confidence bands), sentiment
- Swappable providers via `DATA_SOURCE=mock|live`; Alpha Vantage live provider
- Symbol validation, structured errors (404 / 429 / 503)
- Rate limiting (slowapi), TTL cache with optional Redis (`REDIS_URL`)
- Deterministic mock data (reproducible across restarts)

**Frontend**
- Debounced search autocomplete
- Stock page: candlestick/line price chart, indicator panels, forecast chart, sentiment
- Watchlist (persisted locally) with dedicated `/watchlist` page
- Loading skeletons, error boundaries, mobile bottom navigation, skip link
- Security headers / CSP in `next.config.ts`

## Run
```
# API
cd apps/api && .venv\Scripts\python -m uvicorn app.main:app --reload
# Web
cd apps/web && pnpm dev
# Checks
cd apps/api && .venv\Scripts\python -m pytest
cd apps/web && pnpm lint && pnpm typecheck && pnpm build
```
Live data: set `DATA_SOURCE=live` and `ALPHA_VANTAGE_KEY` in `.env`, restart the API.

## Status
Phases 0-5 complete except deployment.
- Forecast: `trend-ewma-v1` (OLS log-price trend shrunk 50% + EWMA volatility bands), walk-forward backtest vs naive baseline shown in the Backtest factor.
- Sentiment: NewsAPI headlines + finance lexicon when `NEWS_API_KEY` is set, mock otherwise.
- Auth: `POST /api/v1/auth/register|login` returns a JWT (HS256, scrypt hashes). Watchlist: `GET/PUT/DELETE /api/v1/watchlist[/{symbol}]`, SQLite at `DATABASE_PATH`. Web: `/login`; the local watchlist merges into the account on login.
- Tests: 35 pytest, 12 Vitest. Not built: deployment, E2E tests.
- Set a strong `JWT_SECRET` before running anywhere but your machine.
