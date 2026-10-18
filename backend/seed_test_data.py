"""
TEST-ONLY helper: generates a synthetic OHLCV price series and stores
it via the same code path as the real /analyze endpoint, so we can
verify indicators + LSTM training + prediction work end-to-end without
needing live internet access to Yahoo Finance (blocked in this sandbox).

On your own machine this script is NOT needed — yfinance will fetch
real data directly.
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta

from app.database.db import SessionLocal, init_db
from app.services.indicators import add_all_indicators
from app.services.data_fetcher import save_price_history

init_db()

np.random.seed(42)
n_days = 500
start = date.today() - timedelta(days=n_days)
dates = [start + timedelta(days=i) for i in range(n_days)]

# Simulate a random-walk price series with slight upward drift
price = 150.0
closes = []
for _ in range(n_days):
    price *= (1 + np.random.normal(0.0005, 0.015))
    closes.append(price)

closes = np.array(closes)
opens = closes * (1 + np.random.normal(0, 0.003, n_days))
highs = np.maximum(opens, closes) * (1 + np.abs(np.random.normal(0, 0.005, n_days)))
lows = np.minimum(opens, closes) * (1 - np.abs(np.random.normal(0, 0.005, n_days)))
volumes = np.random.randint(1_000_000, 5_000_000, n_days).astype(float)

df = pd.DataFrame({
    "date": dates,
    "open": opens,
    "high": highs,
    "low": lows,
    "close": closes,
    "volume": volumes,
})

enriched = add_all_indicators(df)

db = SessionLocal()
saved = save_price_history(db, "AAPL", enriched)
db.close()

print(f"Seeded {saved} synthetic rows for AAPL (test data, not real prices).")
