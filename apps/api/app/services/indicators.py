from __future__ import annotations
import math
from app.schemas.models import (
    CandleSchema,
    DataPointSchema,
    IndicatorSeriesSchema,
    MacdPointSchema,
    SupportResistanceLevelSchema,
)


def _closes(candles: list[CandleSchema]) -> list[float]:
    return [c.close for c in candles]


def compute_sma(candles: list[CandleSchema], period: int) -> IndicatorSeriesSchema:
    closes = _closes(candles)
    data = []
    for i in range(period - 1, len(closes)):
        value = sum(closes[i - period + 1 : i + 1]) / period
        data.append(DataPointSchema(timestamp=candles[i].timestamp, value=round(value, 4)))
    return IndicatorSeriesSchema(indicator=f"SMA_{period}", period=period, data=data)


def compute_ema(candles: list[CandleSchema], period: int) -> IndicatorSeriesSchema:
    closes = _closes(candles)
    if len(closes) < period:
        return IndicatorSeriesSchema(indicator=f"EMA_{period}", period=period, data=[])
    k = 2 / (period + 1)
    ema = sum(closes[:period]) / period
    data = [DataPointSchema(timestamp=candles[period - 1].timestamp, value=round(ema, 4))]
    for i in range(period, len(closes)):
        ema = closes[i] * k + ema * (1 - k)
        data.append(DataPointSchema(timestamp=candles[i].timestamp, value=round(ema, 4)))
    return IndicatorSeriesSchema(indicator=f"EMA_{period}", period=period, data=data)


def compute_rsi(candles: list[CandleSchema], period: int = 14) -> IndicatorSeriesSchema:
    closes = _closes(candles)
    if len(closes) <= period:
        return IndicatorSeriesSchema(indicator="RSI_14", period=period, data=[])
    gains = [max(closes[i] - closes[i - 1], 0) for i in range(1, len(closes))]
    losses = [max(closes[i - 1] - closes[i], 0) for i in range(1, len(closes))]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    data = []
    for i in range(period, len(closes)):
        if i > period:
            avg_gain = (avg_gain * (period - 1) + gains[i - 1]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i - 1]) / period
        rs = avg_gain / avg_loss if avg_loss != 0 else float("inf")
        rsi = 100 - 100 / (1 + rs)
        data.append(DataPointSchema(timestamp=candles[i].timestamp, value=round(rsi, 2)))
    return IndicatorSeriesSchema(indicator="RSI_14", period=period, data=data)


def _ema_list(values: list[float], period: int) -> list[float]:
    if len(values) < period:
        return []
    k = 2 / (period + 1)
    result = [sum(values[:period]) / period]
    for v in values[period:]:
        result.append(v * k + result[-1] * (1 - k))
    return result


def compute_macd(candles: list[CandleSchema]) -> IndicatorSeriesSchema:
    closes = _closes(candles)
    ema12 = _ema_list(closes, 12)
    ema26 = _ema_list(closes, 26)
    if not ema26:
        return IndicatorSeriesSchema(indicator="MACD", macdData=[])
    offset26 = 26 - 12
    macd_line = [ema12[i + offset26] - ema26[i] for i in range(len(ema26))]
    signal_line = _ema_list(macd_line, 9)
    if not signal_line:
        return IndicatorSeriesSchema(indicator="MACD", macdData=[])
    signal_offset = len(macd_line) - len(signal_line)
    start_idx = 25 + signal_offset
    macd_data = []
    for i, (sig) in enumerate(signal_line):
        candle_idx = start_idx + i
        if candle_idx >= len(candles):
            break
        m = macd_line[signal_offset + i]
        macd_data.append(MacdPointSchema(
            timestamp=candles[candle_idx].timestamp,
            macd=round(m, 4),
            signal=round(sig, 4),
            histogram=round(m - sig, 4),
        ))
    return IndicatorSeriesSchema(indicator="MACD", macdData=macd_data)


def compute_volume_ma(candles: list[CandleSchema], period: int = 20) -> IndicatorSeriesSchema:
    volumes = [float(c.volume) for c in candles]
    data = []
    for i in range(period - 1, len(volumes)):
        value = sum(volumes[i - period + 1 : i + 1]) / period
        data.append(DataPointSchema(timestamp=candles[i].timestamp, value=round(value, 0)))
    return IndicatorSeriesSchema(indicator="VOLUME_MA", period=period, data=data)


def find_support_resistance(
    candles: list[CandleSchema], window: int = 10, tolerance: float = 0.015
) -> list[SupportResistanceLevelSchema]:
    closes = _closes(candles)
    raw: list[tuple[str, float]] = []
    for i in range(window, len(closes) - window):
        segment = closes[i - window : i + window + 1]
        if closes[i] == max(segment):
            raw.append(("resistance", closes[i]))
        elif closes[i] == min(segment):
            raw.append(("support", closes[i]))
    merged: list[SupportResistanceLevelSchema] = []
    for kind, price in raw:
        for existing in merged:
            if existing.type == kind and abs(existing.price - price) / price < tolerance:
                existing.strength = min(existing.strength + 1, 5)
                break
        else:
            merged.append(SupportResistanceLevelSchema(price=round(price, 2), type=kind, strength=1))  # type: ignore[arg-type]
    return merged
