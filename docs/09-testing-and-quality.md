# 09 — Testing and Quality

## Test Pyramid

```
        ┌───────────────┐
        │  E2E (Playwright)│   ~10 tests — full user flows
        ├───────────────┤
        │  Integration   │   ~30 tests — API endpoints, hook + UI
        ├───────────────┤
        │  Unit          │   ~80 tests — indicators, formatters, store
        └───────────────┘
```

---

## Unit Tests

### Indicator correctness (`apps/api/tests/test_indicators.py`)

Verified against manually computed values:

```python
def test_sma_basic():
    closes = [10.0, 11.0, 12.0, 13.0, 14.0]
    candles = [make_candle(c) for c in closes]
    result = compute_sma(candles, period=3)
    assert [p.value for p in result.data] == [11.0, 12.0, 13.0]

def test_ema_matches_reference():
    # EMA(3) with closes [10, 11, 12, 13, 14], k = 0.5
    # Expected: [10.0, 10.5, 11.25, 12.125, 13.0625]
    ...

def test_rsi_neutral_market():
    # 14 days up +1, 14 days down -1 → RSI ≈ 50
    ...

def test_macd_warmup_period():
    # Fewer than 26 candles → empty macdData
    ...

def test_confidence_bands_contain_predicted():
    # lower_80 <= predicted <= upper_80 for all forecast points
    ...
```

### Formatter utilities (`apps/web/src/lib/__tests__/formatters.test.ts`)

```typescript
test("formatPrice USD", () => expect(formatPrice(1234.5, "USD")).toBe("$1,234.50"));
test("formatPrice INR", () => expect(formatPrice(2487.6, "INR")).toBe("₹2,487.60"));
test("formatChange positive", () => expect(formatChange(1.23, 0.64)).toBe("+$1.23 (+0.64%)"));
test("formatChange negative", () => expect(formatChange(-2.10, -1.08)).toBe("-$2.10 (-1.08%)"));
```

### Zustand watchlist store (`apps/web/src/store/__tests__/watchlistStore.test.ts`)

```typescript
test("add item", () => { ... });
test("remove item", () => { ... });
test("no duplicates on re-add", () => { ... });
test("reorder preserves all items", () => { ... });
```

---

## Integration Tests

### FastAPI endpoints (`apps/api/tests/test_routers.py`)

Uses `httpx.AsyncClient` with `TestClient`:

```python
@pytest.fixture
def client():
    from app.main import app
    with TestClient(app) as c:
        yield c

def test_search_returns_results(client):
    r = client.get("/api/v1/search?q=AAPL")
    assert r.status_code == 200
    assert r.json()["results"][0]["symbol"] == "AAPL"

def test_search_min_length(client):
    r = client.get("/api/v1/search?q=A")
    assert r.status_code == 400

def test_quote_known_symbol(client):
    r = client.get("/api/v1/quotes/AAPL")
    data = r.json()
    assert data["symbol"] == "AAPL"
    assert data["price"] > 0

def test_quote_unknown_symbol(client):
    r = client.get("/api/v1/quotes/FAKEXYZ")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "SYMBOL_NOT_FOUND"

def test_forecast_disclaimer_present(client):
    r = client.get("/api/v1/forecast/AAPL?horizon=7")
    assert "Not investment advice" in r.json()["disclaimer"]

def test_forecast_horizon_validation(client):
    r = client.get("/api/v1/forecast/AAPL?horizon=5")  # invalid
    assert r.status_code == 422

def test_candles_range(client):
    for range_key in ["1D", "1W", "1M", "6M", "1Y", "5Y"]:
        r = client.get(f"/api/v1/candles/AAPL?range={range_key}")
        assert r.status_code == 200
        assert len(r.json()["candles"]) > 0
```

### Provider compliance (`apps/api/tests/providers/compliance_test.py`)

Parametrised test that runs against any `MarketDataProvider` implementation:

```python
@pytest.mark.parametrize("provider", [MockMarketDataProvider()])
async def test_provider_search_returns_schema(provider):
    results = await provider.search("AAPL")
    assert all(isinstance(r, SearchResultSchema) for r in results)

async def test_provider_raises_on_unknown(provider):
    with pytest.raises(SymbolNotFoundError):
        await provider.get_quote("UNKNOWNSYMBOL")
```

---

## End-to-End Tests (Playwright)

Located in `apps/web/e2e/`.

```typescript
// e2e/search.spec.ts
test("search for AAPL and navigate to stock page", async ({ page }) => {
  await page.goto("/");
  await page.fill('[aria-label="Search stocks"]', "AAPL");
  await page.waitForSelector('[data-testid="search-result"]');
  await page.click('[data-testid="search-result-AAPL"]');
  await expect(page).toHaveURL(/\/stocks\/AAPL/);
  await expect(page.locator('[data-testid="stock-price"]')).toBeVisible();
});

// e2e/watchlist.spec.ts
test("add and remove from watchlist", async ({ page }) => {
  await page.goto("/stocks/AAPL");
  await page.click('[aria-label="Add AAPL to watchlist"]');
  await page.goto("/");
  await expect(page.locator('[data-testid="watchlist-item-AAPL"]')).toBeVisible();
  await page.click('[aria-label="Remove AAPL from watchlist"]');
  await expect(page.locator('[data-testid="watchlist-item-AAPL"]')).not.toBeVisible();
});

// e2e/disclaimer.spec.ts
test("disclaimer visible on every page", async ({ page }) => {
  for (const url of ["/", "/stocks/AAPL"]) {
    await page.goto(url);
    const disclaimer = page.locator('[data-testid="footer-disclaimer"]');
    await expect(disclaimer).toBeVisible();
    await expect(disclaimer).toContainText("Not investment advice");
  }
});

// e2e/forecast.spec.ts
test("change forecast horizon updates chart", async ({ page }) => {
  await page.goto("/stocks/AAPL");
  await page.click('[data-testid="horizon-30d"]');
  await expect(page.locator('[data-testid="forecast-chart"]')).toBeVisible();
  const disclaimer = page.locator('[data-testid="forecast-disclaimer"]');
  await expect(disclaimer).toBeVisible();
});
```

---

## Lint / Format / Type Check

### Frontend
- **ESLint**: `eslint-config-next` + `@typescript-eslint/strict`
- **Prettier**: `prettier --check .`
- **TypeScript**: `tsc --noEmit`

### Backend
- **Ruff**: `ruff check apps/api/` (replaces flake8 + isort)
- **Black**: `black --check apps/api/`
- **Mypy**: `mypy apps/api/app/`

---

## CI Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]

jobs:
  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
      - run: pnpm install
      - run: pnpm --filter web lint
      - run: pnpm --filter web typecheck
      - run: pnpm --filter web test
      - run: pnpm --filter web build

  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r apps/api/requirements-dev.txt
      - run: ruff check apps/api/
      - run: black --check apps/api/
      - run: mypy apps/api/app/
      - run: pytest apps/api/tests/ -v

  e2e:
    runs-on: ubuntu-latest
    needs: [frontend, backend]
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
      - run: pnpm install
      - run: pnpm exec playwright install chromium
      - run: pnpm --filter web build && pnpm --filter web start &
      - run: cd apps/api && uvicorn app.main:app &
      - run: pnpm --filter web playwright test
```

---

## Definition of Quality Gate (before merging)

- [ ] All unit and integration tests pass
- [ ] No TypeScript errors (`tsc --noEmit`)
- [ ] No ESLint errors
- [ ] Ruff + Black pass on Python code
- [ ] E2E: search + watchlist + disclaimer flows pass
- [ ] Disclaimer visible on all pages (automated check)
- [ ] No `console.error` in browser dev tools on golden paths
