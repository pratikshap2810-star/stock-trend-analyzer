from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.models.stock import StockPrice
from app.schemas import StockPriceOut, AnalyzeRequest, AnalyzeResponse
from app.services.data_fetcher import fetch_and_store

router = APIRouter(prefix="/api/stocks", tags=["stocks"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_stock(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Fetches fresh OHLCV data for a ticker from Yahoo Finance, computes
    SMMA/RSI/MACD, and stores everything in the database.
    """
    try:
        result = fetch_and_store(db, payload.ticker, payload.period)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ticker}/history", response_model=List[StockPriceOut])
def get_history(ticker: str, limit: int = 180, db: Session = Depends(get_db)):
    """Returns stored price + indicator history for a ticker, most recent last."""
    ticker = ticker.upper().strip()
    rows = (
        db.query(StockPrice)
        .filter(StockPrice.ticker == ticker)
        .order_by(StockPrice.date.desc())
        .limit(limit)
        .all()
    )
    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No data for {ticker} yet. Call POST /api/stocks/analyze first.",
        )
    return list(reversed(rows))
