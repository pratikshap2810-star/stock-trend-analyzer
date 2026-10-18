"""
API integration tests using FastAPI's TestClient with an isolated
in-memory SQLite database (separate from your dev stock_analyzer.db).

Run with: pytest tests/test_api.py -v
"""
import sys
import os
import numpy as np
import pandas as pd
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.db import Base, get_db
from app.services.indicators import add_all_indicators
from app.services.data_fetcher import save_price_history

# --- isolated in-memory test database ---
# StaticPool keeps a single shared connection alive for the whole test
# session — required for SQLite ":memory:" since each new connection
# otherwise gets its own blank database.
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    from app.models import stock, prediction, alert  # noqa: F401
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def seed_data(setup_db):
    """Seed synthetic price history directly, bypassing yfinance (no network in CI)."""
    np.random.seed(7)
    n = 120
    dates = [date.today() - timedelta(days=n - i) for i in range(n)]
    price = 100.0
    closes = []
    for _ in range(n):
        price *= 1 + np.random.normal(0.0005, 0.01)
        closes.append(price)
    closes = np.array(closes)
    df = pd.DataFrame({
        "date": dates,
        "open": closes * 0.999,
        "high": closes * 1.005,
        "low": closes * 0.995,
        "close": closes,
        "volume": np.random.randint(1_000_000, 3_000_000, n).astype(float),
    })
    enriched = add_all_indicators(df)
    db = TestingSessionLocal()
    save_price_history(db, "TEST", enriched)
    db.close()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_get_history_returns_seeded_rows(client):
    resp = client.get("/api/stocks/TEST/history?limit=200")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 120
    assert "rsi" in data[0]
    assert "macd" in data[0]


def test_get_history_unknown_ticker_404(client):
    resp = client.get("/api/stocks/NOPE/history")
    assert resp.status_code == 404


def test_create_alert_rule(client):
    resp = client.post("/api/alerts/", json={
        "ticker": "TEST", "email": "user@example.com", "threshold_percent": 1.0
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["ticker"] == "TEST"
    assert body["active"] is True


def test_list_alert_rules(client):
    resp = client.get("/api/alerts/")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_train_and_predict_flow(client):
    # Not enough data / model missing -> predict should fail before training
    resp = client.post("/api/predictions/TEST/train")
    assert resp.status_code == 200
    metrics = resp.json()
    assert metrics["ticker"] == "TEST"
    assert "final_train_loss" in metrics

    resp = client.post("/api/predictions/TEST/predict")
    assert resp.status_code == 200
    pred = resp.json()
    assert pred["trend"] in ("UP", "DOWN")
    assert isinstance(pred["predicted_close"], float)

    resp = client.get("/api/predictions/TEST/history")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_predict_without_training_unknown_ticker(client):
    resp = client.post("/api/predictions/UNKNOWN/predict")
    assert resp.status_code == 404
