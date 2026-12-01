# 06 — Indicators and Forecasting

## Technical Indicators

All indicators are computed server-side in `apps/api/app/services/indicators.py` from the raw OHLCV candle list. The service is a pure Python module with no external dependencies (no pandas required).

---

### Simple Moving Average (SMA)

**Formula:**

```
SMA(n, t) = (C_t + C_{t-1} + … + C_{t-n+1}) / n
```

Where `C_t` is the closing price at time `t`.

**Implementation note:** Sliding window; output starts at index `n-1` (first full window). Points before the warmup period are omitted from the response.

**Parameters used:** 20, 50, 200.

---

### Exponential Moving Average (EMA)

**Formula:**

```
k = 2 / (n + 1)
EMA(t) = C_t × k + EMA(t-1) × (1 - k)
```

Initial value: `EMA(n-1) = SMA(n)` of the first `n` closes.

**Parameters used:** 20, 50.

---

### Relative Strength Index (RSI)

**Formula (Wilder's smoothing):**

```
Gain_t = max(C_t - C_{t-1}, 0)
Loss_t = max(C_{t-1} - C_t, 0)

Initial avg_gain = mean(Gain_1..14)
Initial avg_loss = mean(Loss_1..14)

Subsequent:
  avg_gain = (prev_avg_gain × 13 + Gain_t) / 14
  avg_loss = (prev_avg_loss × 13 + Loss_t) / 14

RS  = avg_gain / avg_loss
RSI = 100 − 100 / (1 + RS)
```

**Warmup:** 14 periods. Display reference lines at 70 (overbought) and 30 (oversold).

---

### MACD

**Formula:**

```
MACD_line   = EMA(12) − EMA(26)
Signal_line = EMA(9) of MACD_line
Histogram   = MACD_line − Signal_line
```

**Warmup:** 26 periods for the first valid MACD value; 35 for the first valid signal.

**Display:**
- MACD line: white/gray
- Signal line: orange
- Histogram: green (positive) / red (negative) bars

---

### Volume Moving Average

```
VolumeMA(20, t) = mean(Volume_{t-19} … Volume_t)
```

Displayed as a line overlaid on volume bars.

---

### Support and Resistance Detection

**Algorithm (rolling window peak detection):**

```python
def find_levels(closes: list[float], window: int = 10) -> list[float]:
    levels = []
    for i in range(window, len(closes) - window):
        segment = closes[i - window : i + window + 1]
        if closes[i] == max(segment):   # local max → resistance
            levels.append(("resistance", closes[i]))
        elif closes[i] == min(segment): # local min → support
            levels.append(("support", closes[i]))
    return merge_nearby(levels, tolerance=0.015)  # merge within 1.5%
```

**Strength:** count how many times price bounced off the level (± tolerance). Strength 1–5 drives line width in the UI.

---

## Indicator Service (`apps/api/app/services/indicators.py`)

```python
from app.schemas.models import CandleSchema, IndicatorSeriesSchema, DataPointSchema, MacdPointSchema, SupportResistanceLevel

def compute_sma(candles: list[CandleSchema], period: int) -> IndicatorSeriesSchema: ...
def compute_ema(candles: list[CandleSchema], period: int) -> IndicatorSeriesSchema: ...
def compute_rsi(candles: list[CandleSchema], period: int = 14) -> IndicatorSeriesSchema: ...
def compute_macd(candles: list[CandleSchema]) -> IndicatorSeriesSchema: ...
def compute_volume_ma(candles: list[CandleSchema], period: int = 20) -> IndicatorSeriesSchema: ...
def find_support_resistance(candles: list[CandleSchema]) -> list[SupportResistanceLevel]: ...
```

Each function is pure (no side effects) and independently testable with known fixture values.

---

## Correctness Test Fixtures

Verified against established references (Investopedia, TradingView):

| Test | Input | Expected output |
|------|-------|-----------------|
| SMA(3) | closes = [10, 11, 12, 13, 14] | [11.0, 12.0, 13.0] |
| EMA(3) | closes = [10, 11, 12, 13, 14], k=0.5 | [10.0, 10.5, 11.25, 12.125, 13.0625] |
| RSI(14) | 14 up days (+1), 14 down days (−1) | ≈ 50.0 at day 28 |
| MACD | Use AAPL 90-day fixture from `mock-data/` | Within 0.01 of reference |

Tests live in `apps/api/tests/test_indicators.py`.

---

## Mock Forecast Method

The mock provider uses **Geometric Brownian Motion (GBM)**, the standard assumption underlying Black-Scholes:

```
S_t = S_0 × exp((μ − ½σ²)t + σ√t × Z)

where:
  S_0 = last historical close
  μ   = small positive drift (seeded per symbol, range −0.001 to 0.002 daily)
  σ   = 20-day historical volatility (seeded per symbol)
  Z   ~ N(0, 1) (seeded for determinism)
  t   = number of trading days ahead
```

**Confidence bands (from lognormal distribution):**

```
lower_80 = S_0 × exp(drift − 1.28 × σ × √t)
upper_80 = S_0 × exp(drift + 1.28 × σ × √t)
lower_95 = S_0 × exp(drift − 1.96 × σ × √t)
upper_95 = S_0 × exp(drift + 1.96 × σ × √t)
```

**Key property:** The seed is `hash(symbol + str(horizon))`, so the same symbol/horizon always returns the same forecast. This makes UI development predictable without a database.

---

## Future ML Service Contract

When `DATA_SOURCE=live` and an ML service is configured:

### Input Feature Vector

```python
class ForecastRequest(BaseModel):
    symbol: str
    horizon: int                     # 1, 7, 30, or 90
    candles: list[CandleSchema]      # last 60 trading days
    indicators: dict[str, list[float]]  # precomputed: sma20, ema50, rsi, macd
    sentiment_score: float           # −1 to 1
    as_of: datetime
```

### Output

```python
class MLForecastResponse(BaseModel):
    symbol: str
    horizon: int
    model_version: str               # e.g. "ml-v1.2.0"
    quantiles: list[QuantilePrediction]

class QuantilePrediction(BaseModel):
    timestamp: datetime
    q025: float                      # 97.5% lower bound
    q100: float                      # 90% lower bound
    q500: float                      # median (predicted)
    q900: float                      # 90% upper bound
    q975: float                      # 97.5% upper bound
```

Mapping to `ForecastSchema`: `lower95=q025, lower80=q100, predicted=q500, upper80=q900, upper95=q975`.

### Model Versioning

- Model version embedded in `Forecast.model` field.
- Different versions can run as separate FastAPI instances behind a version prefix (`/api/v1/forecast/ml/v2`).
- Version changelog tracked in `apps/api/MODELS.md`.

### Backtesting Metrics

| Metric | Description |
|--------|-------------|
| **Directional Accuracy** | % of predictions with correct up/down sign |
| **MAPE** | Mean Absolute Percentage Error on point prediction |
| **Interval Coverage** | % of actuals falling within 80% / 95% bands (should be ≈80% / 95%) |
| **Sharpe (naive)** | Returns of trading on predictions vs. buy-and-hold |

Backtest results logged to `apps/api/backtests/` as JSON, versioned by model and date range.
