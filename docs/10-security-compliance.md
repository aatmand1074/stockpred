# 10 — Security and Compliance

## Disclaimer Placement Rules

| Location | Requirement | Implementation |
|----------|-------------|----------------|
| Every page footer | Always visible, never dismissible | `<Footer>` in root `layout.tsx` |
| Forecast chart | Directly below the chart canvas | `<Disclaimer variant="inline" />` in `ForecastSection` |
| Forecast API response | Embedded in JSON payload | `Forecast.disclaimer` field (always populated) |
| Autocomplete results | Not required (no forecast shown) | — |

**Text (exact):** *"For educational purposes only. Not investment advice. Markets involve risk."*

**Rendering rules:**
- Minimum font size: 12 px.
- Contrast ratio ≥ 4.5:1 against background.
- Cannot be hidden by JavaScript, CSS `display:none`, or scroll position.
- E2E test `disclaimer.spec.ts` verifies presence on every route.

---

## API Key Handling

- All API keys stored in `.env` (never committed to git; `.gitignore` includes `.env`).
- `.env.example` contains placeholder values and instructions; committed to git.
- Keys read via Pydantic `BaseSettings` from environment variables — never hardcoded.
- In Phase 5 (live): keys injected at deploy time via platform secrets (Vercel / Railway dashboard), not in source.
- Keys never logged; FastAPI startup log redacts sensitive env vars.
- Frontend (`apps/web`) only receives `NEXT_PUBLIC_API_URL` — no secret keys.

```python
# apps/api/app/config.py
class Settings(BaseSettings):
    DATA_SOURCE: Literal["mock", "live"] = "mock"
    ALPHA_VANTAGE_KEY: str = Field(default="", repr=False)  # repr=False prevents logging
    POLYGON_KEY:       str = Field(default="", repr=False)
    NEWS_API_KEY:      str = Field(default="", repr=False)
    ML_SERVICE_URL:    str = "http://localhost:9000"
    CORS_ORIGINS:      list[str] = ["http://localhost:3000"]
```

---

## CORS Configuration

```python
# apps/api/app/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,   # e.g. ["https://stockpred.vercel.app"]
    allow_methods=["GET"],                 # read-only API; no POST/DELETE in MVP
    allow_headers=["Content-Type"],
    max_age=600,
)
```

In production: `CORS_ORIGINS` is set to the exact Vercel deployment URL. Wildcard `*` is never used.

---

## Rate Limiting (Phase 5)

Implemented via `slowapi` (FastAPI-compatible `limits`):

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.get("/quotes/{symbol}")
@limiter.limit("60/minute")
async def get_quote(request: Request, symbol: str):
    ...
```

Response on breach:
```json
{ "error": { "code": "RATE_LIMITED", "message": "Too many requests. Try again in 60s.", "status": 429 } }
```

Headers added to all responses: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.

---

## Input Validation

### Symbol sanitisation

```python
import re

SYMBOL_RE = re.compile(r'^[A-Z0-9.]{1,20}$')

def validate_symbol(symbol: str) -> str:
    s = symbol.upper().strip()
    if not SYMBOL_RE.match(s):
        raise HTTPException(status_code=400, detail={
            "error": {"code": "INVALID_SYMBOL", "message": "Symbol must be 1–20 uppercase letters, digits, or '.'", "status": 400}
        })
    return s
```

### Query parameter validation

- `range` validated against allowed set `{"1D","1W","1M","6M","1Y","5Y"}` via `Literal` type.
- `horizon` validated as `Literal[1, 7, 30, 90]` by Pydantic.
- `limit` capped at 20 by `Query(ge=1, le=20)`.

### Frontend

- Search input trimmed and limited to 50 characters before the API call.
- TanStack Query only fires when input is ≥ 2 characters.

---

## Data Licensing and Caveats

| Data type | Mock source | Live source (Phase 5) | License consideration |
|-----------|-------------|----------------------|----------------------|
| OHLCV prices | Seeded GBM generator | Alpha Vantage / Polygon | Per provider ToS; not for redistribution |
| News articles | Static mock objects | NewsAPI / Benzinga | Attribution required; no resale |
| Social sentiment | Synthetic scores | Twitter/Reddit APIs | Subject to platform API ToS changes |
| NSE data | Same mock shape | yfinance / NSE official | yfinance: ToS restricts commercial use; plan to use NSE official data feed |

**UI copy rule:** Never display prices or forecasts as "real-time" in Phase 0–2. All data labeled "Delayed" or "Simulated".

---

## Privacy (Watchlist Data)

- MVP: watchlist stored in `localStorage` only — never transmitted to the server.
- No PII collected in Phase 0–4.
- Phase 5 (user accounts): collect only email + hashed password. No behavioral tracking without consent.
- `localStorage` key: `stockpred-watchlist` (documented in codebase).
- Future: GDPR-compliant deletion API if user accounts are added.

---

## Security Checklist

- [ ] `.env` in `.gitignore`
- [ ] No hardcoded API keys anywhere in source
- [ ] Symbol input sanitised with regex before provider call
- [ ] All query params validated with Pydantic / FastAPI Query constraints
- [ ] CORS restricted to known origin(s)
- [ ] No `eval()`, `dangerouslySetInnerHTML`, or dynamic `import()` from user input
- [ ] `Content-Security-Policy` header set in `next.config.ts` (Phase 4)
- [ ] Dependency audit: `pnpm audit` + `pip-audit` in CI
- [ ] No logging of API keys (Pydantic `repr=False`)
- [ ] Rate limiting on all endpoints (Phase 5)
