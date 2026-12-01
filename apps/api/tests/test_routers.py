from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_search_returns_results(client: TestClient) -> None:
    r = client.get("/api/v1/search?q=AAPL")
    assert r.status_code == 200
    data = r.json()
    assert len(data["results"]) > 0
    assert data["results"][0]["symbol"] == "AAPL"


def test_search_min_length(client: TestClient) -> None:
    r = client.get("/api/v1/search?q=A")
    assert r.status_code == 422  # FastAPI validation


def test_search_nse(client: TestClient) -> None:
    r = client.get("/api/v1/search?q=RELIANCE")
    assert r.status_code == 200
    symbols = [res["symbol"] for res in r.json()["results"]]
    assert "RELIANCE.NS" in symbols


def test_quote_known_symbol(client: TestClient) -> None:
    r = client.get("/api/v1/quotes/AAPL")
    assert r.status_code == 200
    data = r.json()
    assert data["symbol"] == "AAPL"
    assert data["price"] > 0
    assert data["marketStatus"] == "delayed"


def test_quote_unknown_symbol(client: TestClient) -> None:
    r = client.get("/api/v1/quotes/FAKEXYZ")
    assert r.status_code == 404
    assert r.json()["detail"]["error"]["code"] == "SYMBOL_NOT_FOUND"


def test_candles_all_ranges(client: TestClient) -> None:
    for range_key in ["1D", "1W", "1M", "6M", "1Y", "5Y"]:
        r = client.get(f"/api/v1/candles/AAPL?range={range_key}")
        assert r.status_code == 200, f"Failed for range {range_key}"
        assert len(r.json()["candles"]) > 0


def test_candles_unknown_symbol(client: TestClient) -> None:
    r = client.get("/api/v1/candles/FAKEXYZ?range=1M")
    assert r.status_code == 404


def test_forecast_disclaimer_present(client: TestClient) -> None:
    r = client.get("/api/v1/forecast/AAPL?horizon=7")
    assert r.status_code == 200
    data = r.json()
    assert "Not investment advice" in data["disclaimer"]
    assert len(data["points"]) == 7


def test_forecast_all_horizons(client: TestClient) -> None:
    for horizon in [1, 7, 30, 90]:
        r = client.get(f"/api/v1/forecast/AAPL?horizon={horizon}")
        assert r.status_code == 200
        assert len(r.json()["points"]) == horizon


def test_forecast_invalid_horizon(client: TestClient) -> None:
    r = client.get("/api/v1/forecast/AAPL?horizon=5")
    assert r.status_code == 422  # Literal validation


def test_sentiment_returns_score(client: TestClient) -> None:
    r = client.get("/api/v1/sentiment/AAPL")
    assert r.status_code == 200
    data = r.json()
    assert -1.0 <= data["score"] <= 1.0
    assert data["label"] in ("positive", "neutral", "negative")
    assert len(data["articles"]) > 0


def test_indicators_default(client: TestClient) -> None:
    r = client.get("/api/v1/indicators/AAPL")
    assert r.status_code == 200
    data = r.json()
    assert "series" in data
    assert "supportResistance" in data
