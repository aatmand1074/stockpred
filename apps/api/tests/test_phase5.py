import math
import pytest
from app.providers.ml.forecast import backtest, fit
from app.providers.live.newsapi import label_for, score_text


def test_fit_recovers_trend_and_vol():
    closes = [100 * math.exp(0.001 * i) for i in range(200)]
    drift, vol = fit(closes)
    assert drift == pytest.approx(0.0005, rel=1e-3)  # shrunk by half
    assert vol == pytest.approx(0.001, rel=1e-2)


def test_backtest_beats_naive_on_trending_series():
    closes = [100 * math.exp(0.002 * i) for i in range(200)]
    bt = backtest(closes, 7)
    assert bt["samples"] == 40
    assert bt["mape"] < bt["naive_mape"]
    assert bt["direction_acc"] == 100


def test_lexicon_scoring():
    assert score_text("Apple beats estimates, shares surge") == 1.0
    assert score_text("Tesla shares plunge after recall") == -1.0
    assert score_text("Company holds annual meeting") == 0.0
    assert label_for(0.5) == "positive" and label_for(-0.5) == "negative" and label_for(0) == "neutral"


def test_forecast_uses_ml_model(client):
    r = client.get("/api/v1/forecast/AAPL?horizon=7")
    assert r.status_code == 200
    body = r.json()
    assert body["model"] == "trend-ewma-v1"
    assert len(body["points"]) == 7
    assert any(f["name"] == "Backtest" for f in body["factors"])
    p = body["points"][-1]
    assert p["lower95"] <= p["lower80"] <= p["predicted"] <= p["upper80"] <= p["upper95"]


def test_auth_and_watchlist_flow(client):
    creds = {"email": "Trader@Example.com", "password": "s3cretpass"}
    r = client.post("/api/v1/auth/register", json=creds)
    assert r.status_code == 201
    assert client.post("/api/v1/auth/register", json=creds).status_code == 409
    assert client.post("/api/v1/auth/login", json={**creds, "password": "wrongpass1"}).status_code == 401
    token = client.post("/api/v1/auth/login", json=creds).json()["token"]
    h = {"Authorization": f"Bearer {token}"}

    assert client.get("/api/v1/watchlist").status_code == 401
    assert client.get("/api/v1/watchlist", headers={"Authorization": "Bearer junk"}).status_code == 401
    item = {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ", "currency": "USD", "addedAt": "2026-12-01T00:00:00Z"}
    assert client.put("/api/v1/watchlist/AAPL", json=item, headers=h).status_code == 204
    assert client.put("/api/v1/watchlist/AAPL", json=item, headers=h).status_code == 204  # idempotent
    assert [i["symbol"] for i in client.get("/api/v1/watchlist", headers=h).json()] == ["AAPL"]
    assert client.put("/api/v1/watchlist/MSFT", json=item, headers=h).status_code == 400  # path/body mismatch

    # another user cannot see this list
    t2 = client.post("/api/v1/auth/register", json={"email": "other@example.com", "password": "anotherpass"}).json()["token"]
    assert client.get("/api/v1/watchlist", headers={"Authorization": f"Bearer {t2}"}).json() == []

    assert client.delete("/api/v1/watchlist/AAPL", headers=h).status_code == 204
    assert client.get("/api/v1/watchlist", headers=h).json() == []


def test_register_validation(client):
    assert client.post("/api/v1/auth/register", json={"email": "bad", "password": "longenough"}).status_code == 422
    assert client.post("/api/v1/auth/register", json={"email": "a@b.co", "password": "short"}).status_code == 422
