"""
StockPrice: one row per (ticker, date) OHLCV candle, plus the
technical indicators computed for that row (SMMA, RSI, MACD).
Storing indicators alongside price avoids recomputing them on every
dashboard request.
"""
from sqlalchemy import Column, Integer, String, Float, Date, UniqueConstraint
from app.database.db import Base


class StockPrice(Base):
    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), index=True, nullable=False)
    date = Column(Date, index=True, nullable=False)

    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    # --- Technical indicators ---
    smma = Column(Float, nullable=True)          # Smoothed Moving Average
    rsi = Column(Float, nullable=True)            # Relative Strength Index
    macd = Column(Float, nullable=True)           # MACD line
    macd_signal = Column(Float, nullable=True)    # MACD signal line
    macd_hist = Column(Float, nullable=True)      # MACD histogram

    __table_args__ = (
        UniqueConstraint("ticker", "date", name="uix_ticker_date"),
    )
