# StockPred — Stock Prediction Web Application

> **Disclaimer:** For educational purposes only. Not investment advice. Markets involve risk.

A modern finance dashboard for analyzing stock price movements using historical data, technical indicators, and simulated forecasts. Built with Next.js, FastAPI, and TradingView Lightweight Charts.

---

## Features

- Symbol search with autocomplete (US and Indian NSE tickers)
- Interactive price charts (candlestick / line, 1D–5Y range selector, zoom, crosshair)
- Price forecasts with 80% and 95% confidence bands
- Technical indicators: SMA, EMA, RSI, MACD, Support/Resistance
- News and social sentiment analysis
- Plain-English forecast explanation panel
- Persistent watchlist (localStorage → future: user accounts)
- Responsive dark-navy finance UI (WCAG AA accessible)

**Data is simulated.** The app starts with deterministic mock data. It is designed to swap to live market APIs with a single environment variable change.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15, TypeScript, Tailwind CSS |
| Charts | TradingView Lightweight Charts v4 |
| State | TanStack Query v5 + Zustand |
| Backend | Python FastAPI + Pydantic v2 |
| Testing | Vitest, Playwright, pytest |

---

## Running Locally (Planned)

> These steps will work after Phase 0 scaffolding is complete.

### Prerequisites

- Node.js 20+
- pnpm 9+
- Python 3.12+

### Setup

```bash
# Clone and install
git clone https://github.com/your-username/stockpredection.git
cd stockpredection
cp .env.example .env
pnpm install

# Start the API (in one terminal)
cd apps/api
pip install -r requirements.txt
uvicorn app.main:app --reload
# → http://localhost:8000/api/v1/docs

# Start the web app (in another terminal)
cd apps/web
pnpm dev
# → http://localhost:3000
```

### Environment Variables

See `.env.example` for the full list. Key settings:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATA_SOURCE` | `mock` | `mock` or `live` |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | FastAPI base URL |
| `ALPHA_VANTAGE_KEY` | — | Required only when `DATA_SOURCE=live` |

---

## Documentation

| Document | Description |
|----------|-------------|
| [01-requirements.md](docs/01-requirements.md) | Functional/non-functional requirements, user stories |
| [02-architecture.md](docs/02-architecture.md) | System diagrams, data flow, mock-to-live strategy |
| [03-tech-decisions.md](docs/03-tech-decisions.md) | ADR-style technology decisions |
| [04-data-models-and-api.md](docs/04-data-models-and-api.md) | TypeScript types, Pydantic models, REST API contract |
| [05-provider-interfaces.md](docs/05-provider-interfaces.md) | Abstract provider interfaces and mock implementations |
| [06-indicators-and-forecasting.md](docs/06-indicators-and-forecasting.md) | Indicator formulas, mock forecast method, ML contract |
| [07-frontend-design.md](docs/07-frontend-design.md) | Component tree, design tokens, layout sketches, a11y |
| [08-folder-structure.md](docs/08-folder-structure.md) | Full monorepo directory tree |
| [09-testing-and-quality.md](docs/09-testing-and-quality.md) | Test pyramid, test examples, CI pipeline |
| [10-security-compliance.md](docs/10-security-compliance.md) | Disclaimer rules, API keys, CORS, data licensing |
| [11-roadmap.md](docs/11-roadmap.md) | Phased implementation plan with effort estimates |

---

## Project Status

Currently in **Phase 0 — Scaffolding and Documentation**.

See [11-roadmap.md](docs/11-roadmap.md) for the full implementation plan.

---

## License

MIT. Market data is simulated; not for commercial use without a licensed data provider.
