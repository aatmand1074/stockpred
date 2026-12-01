from datetime import datetime, timezone
from app.schemas.models import CandleSchema
from app.services.indicators import compute_sma, compute_ema, compute_rsi, compute_macd, compute_volume_ma


def _make_candles(closes: list[float]) -> list[CandleSchema]:
    base = datetime(2024, 1, 1, tzinfo=timezone.utc)
    from datetime import timedelta
    return [
        CandleSchema(
            timestamp=base + timedelta(days=i),
            open=c, high=c * 1.01, low=c * 0.99, close=c, volume=1_000_000
        )
        for i, c in enumerate(closes)
    ]


def test_sma_basic() -> None:
    candles = _make_candles([10.0, 11.0, 12.0, 13.0, 14.0])
    result = compute_sma(candles, period=3)
    assert [p.value for p in result.data] == [11.0, 12.0, 13.0]


def test_sma_insufficient_data() -> None:
    candles = _make_candles([10.0, 11.0])
    result = compute_sma(candles, period=3)
    assert result.data == []


def test_ema_first_value_equals_sma() -> None:
    closes = [10.0, 10.0, 10.0, 11.0]
    candles = _make_candles(closes)
    result = compute_ema(candles, period=3)
    # First EMA = SMA(3) of [10, 10, 10] = 10.0
    assert result.data[0].value == 10.0


def test_rsi_all_up_days() -> None:
    # 20 days all up → RSI should be 100
    closes = [float(100 + i) for i in range(20)]
    candles = _make_candles(closes)
    result = compute_rsi(candles, period=14)
    assert result.data[-1].value == 100.0


def test_rsi_all_down_days() -> None:
    # 20 days all down → RSI should be 0
    closes = [float(120 - i) for i in range(20)]
    candles = _make_candles(closes)
    result = compute_rsi(candles, period=14)
    assert result.data[-1].value == 0.0


def test_macd_requires_26_candles() -> None:
    candles = _make_candles([float(i) for i in range(10)])
    result = compute_macd(candles)
    assert result.macdData == []


def test_macd_produces_data_with_enough_candles() -> None:
    import math, random
    rng = random.Random(42)
    closes = [100.0]
    for _ in range(60):
        closes.append(round(closes[-1] * math.exp(rng.gauss(0, 0.01)), 2))
    candles = _make_candles(closes)
    result = compute_macd(candles)
    assert result.macdData is not None
    assert len(result.macdData) > 0


def test_volume_ma_basic() -> None:
    candles = _make_candles([100.0] * 25)
    for c in candles:
        c.volume = 1_000_000
    result = compute_volume_ma(candles, period=5)
    assert all(p.value == 1_000_000.0 for p in result.data)


def test_confidence_bands_contain_predicted() -> None:
    import asyncio
    from app.providers.mock.forecast import MockForecastProvider
    provider = MockForecastProvider()
    forecast = asyncio.run(provider.get_forecast("AAPL", 7))
    for point in forecast.points:
        assert point.lower80 <= point.predicted <= point.upper80, f"80% band violated at {point.timestamp}"
        assert point.lower95 <= point.lower80, f"95% lower not below 80% lower at {point.timestamp}"
        assert point.upper95 >= point.upper80, f"95% upper not above 80% upper at {point.timestamp}"
