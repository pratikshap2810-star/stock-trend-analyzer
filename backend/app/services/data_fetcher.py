"""
Fetches OHLCV stock data from Yahoo Finance (via yfinance), computes
indicators, and upserts the results into the stock_prices table.
"""
import yfinance as yf
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from app.models.stock import StockPrice
from app.services.indicators import add_all_indicators


def fetch_price_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    """
    Downloads OHLCV history for a ticker using yfinance.
    Returns a DataFrame indexed by date with lowercase column names.
    """
    data = yf.download(ticker, period=period, progress=False, auto_adjust=True)

    if data.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'. Check the symbol.")

    # yfinance can return MultiIndex columns for a single ticker in
    # newer versions — flatten to simple lowercase names.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [c[0].lower() for c in data.columns]
    else:
        data.columns = [c.lower() for c in data.columns]

    data = data.reset_index()
    data.rename(columns={"Date": "date"}, inplace=True)
    data["date"] = pd.to_datetime(data["date"]).dt.date

    return data[["date", "open", "high", "low", "close", "volume"]]


def save_price_history(db: Session, ticker: str, df: pd.DataFrame) -> int:
    """
    Upserts rows into stock_prices. Returns count of rows written.
    Works for both SQLite (dev) and MySQL (production) since it uses
    a simple query-then-insert-or-update approach rather than a
    dialect-specific upsert statement.
    """
    saved = 0
    for _, row in df.iterrows():
        existing = (
            db.query(StockPrice)
            .filter(StockPrice.ticker == ticker, StockPrice.date == row["date"])
            .first()
        )
        if existing:
            for col in ["open", "high", "low", "close", "volume",
                        "smma", "rsi", "macd", "macd_signal", "macd_hist"]:
                val = row.get(col)
                if val is not None and not pd.isna(val):
                    setattr(existing, col, float(val))
        else:
            record = StockPrice(
                ticker=ticker,
                date=row["date"],
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                volume=float(row["volume"]),
                smma=None if pd.isna(row.get("smma")) else float(row.get("smma")),
                rsi=None if pd.isna(row.get("rsi")) else float(row.get("rsi")),
                macd=None if pd.isna(row.get("macd")) else float(row.get("macd")),
                macd_signal=None if pd.isna(row.get("macd_signal")) else float(row.get("macd_signal")),
                macd_hist=None if pd.isna(row.get("macd_hist")) else float(row.get("macd_hist")),
            )
            db.add(record)
        saved += 1

    db.commit()
    return saved


def fetch_and_store(db: Session, ticker: str, period: str = "1y") -> dict:
    """High-level entry point used by the /analyze route."""
    ticker = ticker.upper().strip()
    raw_df = fetch_price_history(ticker, period)
    enriched_df = add_all_indicators(raw_df)
    saved = save_price_history(db, ticker, enriched_df)

    return {
        "ticker": ticker,
        "rows_fetched": len(raw_df),
        "rows_saved": saved,
        "message": f"Fetched and stored {saved} rows of {ticker} with indicators.",
    }
