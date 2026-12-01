from __future__ import annotations

import pytest

from app.providers.exceptions import RateLimitError, SymbolNotFoundError
from app.providers.live.alpha_vantage import AlphaVantageProvider


def make_provider(responses: dict[str, dict]) -> AlphaVantageProvider:
    """Provider whose _request returns canned payloads keyed by function name."""
    provider = AlphaVantageProvider(api_key="test-key")

    async def fake_request(params: dict) -> dict:
        payload = responses[params["function"]]
        if isinstance(payload, Exception):
            raise payload
        return payload

    provider._request = fake_request  # type: ignore[method-assign]
    return provider


def test_requires_api_key():
    with pytest.raises(ValueError):
        AlphaVantageProvider(api_key="")


@pytest.mark.asyncio
async def test_search_parses_matches():
    provider = make_provider({
        "SYMBOL_SEARCH": {"bestMatches": [
            {"1. symbol": "AAPL", "2. name": "Apple Inc.", "4. region": "United States", "8. currency": "USD"},
            {"1. symbol": "RELIANCE.NS", "2. name": "Reliance", "4. region": "India/NSE", "8. currency": "INR"},
        ]}
    })
    results = await provider.search("apple")
    assert results[0].symbol == "AAPL"
    assert results[1].currency == "INR"
    assert results[1].exchange == "NSE"


@pytest.mark.asyncio
async def test_quote_parses_global_quote_and_overview():
    provider = make_provider({
        "GLOBAL_QUOTE": {"Global Quote": {
            "05. price": "193.42", "09. change": "1.20",
            "10. change percent": "0.62%", "06. volume": "52000000",
        }},
        "OVERVIEW": {"Name": "Apple Inc.", "MarketCapitalization": "3000000000000",
                     "52WeekHigh": "199.6", "52WeekLow": "150.1", "Exchange": "NASDAQ"},
    })
    quote = await provider.get_quote("AAPL")
    assert quote.price == 193.42
    assert quote.name == "Apple Inc."
    assert quote.changePercent == 0.62
    assert quote.weekHigh52 == 199.6


@pytest.mark.asyncio
async def test_quote_survives_overview_rate_limit():
    provider = make_provider({
        "GLOBAL_QUOTE": {"Global Quote": {"05. price": "10.0", "09. change": "0",
                                          "10. change percent": "0%", "06. volume": "100"}},
        "OVERVIEW": RateLimitError("throttled"),
    })
    quote = await provider.get_quote("AAPL")
    assert quote.price == 10.0
    assert quote.name == "AAPL"


@pytest.mark.asyncio
async def test_quote_unknown_symbol_raises():
    provider = make_provider({"GLOBAL_QUOTE": {"Global Quote": {}}})
    with pytest.raises(SymbolNotFoundError):
        await provider.get_quote("FAKEXYZ")


@pytest.mark.asyncio
async def test_candles_sorted_and_sliced():
    series = {
        f"2026-11-{day:02d}": {"1. open": "1", "2. high": "2", "3. low": "0.5",
                               "4. close": "1.5", "5. volume": "100"}
        for day in range(1, 11)
    }
    provider = make_provider({"TIME_SERIES_DAILY": {"Time Series (Daily)": series}})
    candles = await provider.get_candles("AAPL", "1W")
    assert len(candles) == 7
    assert candles[0].timestamp < candles[-1].timestamp


@pytest.mark.asyncio
async def test_candles_unknown_symbol_raises():
    provider = make_provider({"TIME_SERIES_DAILY": {}})
    with pytest.raises(SymbolNotFoundError):
        await provider.get_candles("FAKEXYZ", "1M")
