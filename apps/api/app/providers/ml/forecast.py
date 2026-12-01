"""Statistical forecast fitted on real candle history.

Model: log-price linear trend (OLS over a lookback window, shrunk toward zero drift)
plus EWMA volatility (RiskMetrics, lambda=0.94) for the confidence bands.
Each forecast carries a walk-forward backtest against the naive "last close" baseline.
"""
from __future__ import annotations
import math
from datetime import datetime, timedelta, timezone

from app.providers.base import ForecastProvider, MarketDataProvider
from app.schemas.models import CandleSchema, ForecastFactorSchema, ForecastPointSchema, ForecastSchema
from app.services.indicators import compute_rsi, compute_sma

DISCLAIMER = "For educational purposes only. Not investment advice. Markets involve risk."
LOOKBACK = 60
SHRINK = 0.5  # halve the fitted trend: raw OLS drift overfits short windows
EWMA_LAMBDA = 0.94
BACKTEST_ORIGINS = 40


def fit(closes: list[float]) -> tuple[float, float]:
    """Return (daily log drift, daily log volatility) from closing prices."""
    window = [math.log(c) for c in closes[-LOOKBACK:]]
    n = len(window)
    x_mean = (n - 1) / 2
    y_mean = sum(window) / n
    sxx = sum((i - x_mean) ** 2 for i in range(n))
    slope = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(window)) / sxx if sxx else 0.0
    returns = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
    var = returns[0] ** 2 if returns else 0.0
    for r in returns[1:]:
        var = EWMA_LAMBDA * var + (1 - EWMA_LAMBDA) * r * r
    return slope * SHRINK, math.sqrt(var)


def backtest(closes: list[float], horizon: int) -> dict[str, float]:
    """Walk-forward: fit on data up to each origin, predict `horizon` days ahead."""
    model_err = naive_err = hits = 0.0
    n = 0
    last_origin = len(closes) - horizon - 1
    for origin in range(max(LOOKBACK + 1, last_origin - BACKTEST_ORIGINS + 1), last_origin + 1):
        hist = closes[: origin + 1]
        drift, _ = fit(hist)
        pred = hist[-1] * math.exp(drift * horizon)
        actual = closes[origin + horizon]
        model_err += abs(pred - actual) / actual
        naive_err += abs(hist[-1] - actual) / actual
        hits += (pred >= hist[-1]) == (actual >= hist[-1])
        n += 1
    if n == 0:
        return {}
    return {"mape": 100 * model_err / n, "naive_mape": 100 * naive_err / n, "direction_acc": 100 * hits / n, "samples": n}


class MLForecastProvider(ForecastProvider):
    def __init__(self, market: MarketDataProvider) -> None:
        self.market = market

    async def get_forecast(self, symbol: str, horizon: int) -> ForecastSchema:
        candles: list[CandleSchema] = await self.market.get_candles(symbol, "5Y")
        closes = [c.close for c in candles]
        if len(closes) < LOOKBACK + 2:
            raise ValueError(f"Not enough history to forecast {symbol}")
        drift, vol = fit(closes)
        last = closes[-1]
        start = candles[-1].timestamp
        points = []
        for t in range(1, horizon + 1):
            mid = drift * t
            spread = vol * math.sqrt(t)
            points.append(ForecastPointSchema(
                timestamp=start + timedelta(days=t),
                predicted=round(last * math.exp(mid), 2),
                lower80=round(last * math.exp(mid - 1.28 * spread), 2),
                upper80=round(last * math.exp(mid + 1.28 * spread), 2),
                lower95=round(last * math.exp(mid - 1.96 * spread), 2),
                upper95=round(last * math.exp(mid + 1.96 * spread), 2),
            ))
        return ForecastSchema(
            symbol=symbol, horizon=horizon,  # type: ignore[arg-type]
            generatedAt=datetime.now(timezone.utc), model="trend-ewma-v1",
            disclaimer=DISCLAIMER, points=points,
            factors=_factors(candles, drift, vol, backtest(closes, horizon), horizon),
        )


def _factors(candles: list[CandleSchema], drift: float, vol: float, bt: dict, horizon: int) -> list[ForecastFactorSchema]:
    last = candles[-1].close
    sma50 = compute_sma(candles, 50).data
    rsi = compute_rsi(candles).data
    trend_dir = "bullish" if drift > 0.0002 else "bearish" if drift < -0.0002 else "neutral"
    factors = [
        ForecastFactorSchema(name="Trend", direction=trend_dir, weight=0.35,
            description=f"Fitted {LOOKBACK}-day trend: {drift * 252 * 100:+.1f}% annualised."),
        ForecastFactorSchema(name="Volatility", direction="neutral", weight=0.2,
            description=f"EWMA daily volatility {vol * 100:.2f}% ({vol * math.sqrt(252) * 100:.1f}% annualised)."),
    ]
    if sma50:
        above = last > sma50[-1].value
        factors.append(ForecastFactorSchema(name="SMA 50", direction="bullish" if above else "bearish", weight=0.2,
            description=f"Price {'above' if above else 'below'} the 50-day SMA ({sma50[-1].value:.2f})."))
    if rsi:
        r = rsi[-1].value
        d = "bearish" if r > 70 else "bullish" if r < 30 else "neutral"
        factors.append(ForecastFactorSchema(name="Momentum (RSI)", direction=d, weight=0.15,
            description=f"RSI {r:.0f}: {'overbought' if r > 70 else 'oversold' if r < 30 else 'neutral zone'}."))
    if bt:
        better = bt["mape"] < bt["naive_mape"]
        factors.append(ForecastFactorSchema(name="Backtest", direction="bullish" if better else "neutral", weight=0.1,
            description=f"{horizon}-day walk-forward over {bt['samples']} origins: MAPE {bt['mape']:.2f}% "
                        f"vs naive {bt['naive_mape']:.2f}%, direction hit rate {bt['direction_acc']:.0f}%."))
    return factors
