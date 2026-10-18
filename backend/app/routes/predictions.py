import pandas as pd
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.models.stock import StockPrice
from app.models.prediction import Prediction
from app.schemas import PredictionOut
from app.services.lstm_model import train_model, predict_next_close
from app.services.alert_service import check_and_send_alerts

router = APIRouter(prefix="/api/predictions", tags=["predictions"])


def _get_closes(db: Session, ticker: str) -> pd.Series:
    rows = (
        db.query(StockPrice)
        .filter(StockPrice.ticker == ticker)
        .order_by(StockPrice.date.asc())
        .all()
    )
    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No price data for {ticker}. Call POST /api/stocks/analyze first.",
        )
    return pd.Series([r.close for r in rows], index=[r.date for r in rows])


@router.post("/{ticker}/train")
def train(ticker: str, db: Session = Depends(get_db)):
    """Trains (or retrains) the LSTM model for this ticker on stored history."""
    ticker = ticker.upper().strip()
    closes = _get_closes(db, ticker)
    try:
        metrics = train_model(closes, ticker)
        return metrics
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{ticker}/predict", response_model=PredictionOut)
def predict(ticker: str, db: Session = Depends(get_db)):
    """
    Predicts the next trading day's close using the trained LSTM,
    saves the prediction, and fires any matching alert rules.
    """
    ticker = ticker.upper().strip()
    closes = _get_closes(db, ticker)

    try:
        result = predict_next_close(closes, ticker)
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    last_date = closes.index[-1]
    target_date = last_date + timedelta(days=1)

    record = Prediction(
        ticker=ticker,
        target_date=target_date,
        predicted_close=result["predicted_close"],
        trend=result["trend"],
        confidence=None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    check_and_send_alerts(
        db, ticker,
        predicted_close=result["predicted_close"],
        last_close=result["last_actual_close"],
        pct_change=result["percent_change"],
        trend=result["trend"],
    )

    return record


@router.get("/{ticker}/history", response_model=List[PredictionOut])
def prediction_history(ticker: str, db: Session = Depends(get_db)):
    ticker = ticker.upper().strip()
    rows = (
        db.query(Prediction)
        .filter(Prediction.ticker == ticker)
        .order_by(Prediction.created_at.desc())
        .all()
    )
    return rows
