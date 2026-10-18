# Trendline — Stock Market Trend Analyzer & Alert System

A full-stack project combining data analysis, deep learning, and web
development: fetches stock price history, computes technical
indicators (SMMA, RSI, MACD), forecasts the next closing price with
an LSTM neural network, displays it all on a React dashboard, and
emails alerts when a forecast crosses a threshold you set.

```
USER → React frontend → FastAPI backend → { indicators, LSTM model, MySQL/SQLite DB }
```

## Quick start (easiest way)

**Easiest:** double-click `run.bat` (Windows) or run `./run.sh` (Mac/Linux). It starts everything and opens the website.

Or, to start each part yourself, open two terminals in this folder.

| | Mac / Linux | Windows |
|---|---|---|
| Terminal 1 | `./start-backend.sh` | `start-backend.bat` |
| Terminal 2 | `./start-frontend.sh` | `start-frontend.bat` |

Then open **http://localhost:5173**, type a stock symbol (for example `AAPL`) and press **Analyze**. One click downloads the data, trains the model and shows the prediction. No Streamlit is used: the site is React and the API is FastAPI.

The detailed setup below is only needed if you want MySQL or email alerts.

## What's included

```
stock-trend-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, router wiring
│   │   ├── config.py            # reads .env
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── database/db.py       # SQLAlchemy engine/session (MySQL or SQLite)
│   │   ├── models/               # stock.py, prediction.py, alert.py
│   │   ├── routes/               # stocks.py, predictions.py, alerts.py
│   │   └── services/
│   │       ├── indicators.py     # SMMA, RSI, MACD — hand-implemented
│   │       ├── data_fetcher.py   # yfinance download + save to DB
│   │       ├── lstm_model.py     # build/train/predict with Keras LSTM
│   │       └── alert_service.py  # SendGrid email alerts
│   ├── tests/                    # pytest — 14 tests, all passing
│   ├── seed_test_data.py         # generates synthetic data (dev/offline use)
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── App.jsx                # main dashboard
    │   ├── api.js                 # fetch calls to the backend
    │   └── components/            # PriceChart, RsiChart, MacdChart
    └── package.json
```

This maps directly onto your architecture diagram: React frontend →
FastAPI backend → (indicators / LSTM model / database) → results
dashboard, with a `tests/` module covering the analysis and API layers.

## 1. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Database

By default `.env` points at a local SQLite file (`stock_analyzer.db`)
so you can run everything immediately with zero setup. To use MySQL
instead (recommended for your final submission):

```sql
CREATE DATABASE stock_analyzer;
CREATE USER 'stockapp'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON stock_analyzer.* TO 'stockapp'@'localhost';
FLUSH PRIVILEGES;
```

Then in `.env`:
```
DATABASE_URL=mysql+pymysql://stockapp:yourpassword@localhost/stock_analyzer
```

No code changes are needed — SQLAlchemy handles both dialects
identically; only the connection string changes.

### Run the API

```bash
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/health` — you should see
`{"status": "ok", ...}`. Interactive API docs are auto-generated at
`http://127.0.0.1:8000/docs`.

## 2. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. Enter a ticker (e.g. `AAPL`, `TSLA`,
`INFY.NS` for NSE-listed stocks) and click **Fetch & analyze**.

## 3. Using the app

1. **Analyze** (one button runs all three steps) — downloads price history via `yfinance` and
   computes SMMA(14), RSI(14), and MACD, storing everything in your
   database.
2. **Train model & predict** — trains a small 2-layer LSTM on the
   ticker's closing-price history (takes ~10-30 seconds depending on
   your machine) and forecasts the next trading day's close.
3. **Save alert** — enter an email and a % threshold. Next time you
   run a prediction for that ticker that crosses the threshold, an
   email fires automatically (see SendGrid setup below).

## 4. Email alerts (SendGrid)

Leave `SENDGRID_API_KEY` blank in `.env` during development — the app
runs in "dev mode" and just logs what it would have sent, so nothing
breaks without a key. To send real emails:

1. Create a free SendGrid account and verify a sender email.
2. Generate an API key (Settings → API Keys).
3. In `.env`:
   ```
   SENDGRID_API_KEY=your_key_here
   ALERT_FROM_EMAIL=your_verified_sender@example.com
   ```

## 5. Testing module

```bash
cd backend
pytest tests/ -v
```

14 tests covering:
- **Indicator math** (`test_indicators.py`) — SMMA seeding/shape, RSI
  bounds (0-100) and edge cases, MACD histogram identity.
- **API integration** (`test_api.py`) — health check, history
  endpoint (found/not-found), alert rule CRUD, and the full
  train → predict → history flow, all against an isolated in-memory
  database so it never touches your real data.

## 6. Why a synthetic-data seed script exists

`backend/seed_test_data.py` generates a random-walk price series and
saves it through the exact same code path as the real `/analyze`
endpoint. It exists purely so the app can be smoke-tested in
network-restricted environments (like the sandbox this was built in,
which blocks Yahoo Finance). **You don't need it** — on your own
machine with normal internet access, `yfinance` fetches real data
directly the moment you click "Fetch & analyze." Delete the file if
you don't want it in your submission.

## 7. Notes on the indicators (for your report/viva)

- **SMMA** (Smoothed Moving Average / Wilder's MA): weights all prior
  prices, not just the current window, so it reacts more slowly than
  a simple moving average.
- **RSI** (Relative Strength Index): 0-100 oscillator from the ratio
  of average gains to average losses over 14 days, using Wilder's
  smoothing (an EMA with α = 1/14). >70 is "overbought," <30 is
  "oversold."
- **MACD**: difference between a 12-day and 26-day EMA of closing
  price (the MACD line), smoothed again with a 9-day EMA (the signal
  line). The histogram (MACD − signal) shows momentum shifts.

## 8. Notes on the LSTM model (for your report/viva)

- Input: the previous 60 days of closing prices, scaled to [0, 1]
  with `MinMaxScaler`.
- Architecture: LSTM(50) → Dropout(0.2) → LSTM(50) → Dropout(0.2) →
  Dense(25) → Dense(1), trained with Adam and MSE loss.
- One model is trained **per ticker** and saved to
  `backend/trained_models/`, since price dynamics differ across
  stocks.
- This is a next-day point forecast, not a multi-day trend model —
  a reasonable scope for a course project, and easy to explain in a
  viva.

## Known limitations (worth mentioning honestly in your report)

- Next-day LSTM forecasts on noisy stock data are inherently
  approximate — this project demonstrates the pipeline and technique,
  not a trading strategy.
- `yfinance` depends on Yahoo Finance's unofficial endpoint and can
  occasionally rate-limit or change format.
- No authentication layer — fine for a class project, would need
  adding before any real deployment.
