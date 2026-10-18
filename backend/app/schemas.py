"""
Pydantic schemas define the shape of data going in/out of the API.
Keeping these separate from the SQLAlchemy models (app/models/) is a
deliberate best practice: DB models describe storage, schemas describe
the API contract — they're allowed to diverge.
"""
from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional


class StockPriceOut(BaseModel):
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    smma: Optional[float] = None
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_hist: Optional[float] = None

    class Config:
        from_attributes = True


class PredictionOut(BaseModel):
    ticker: str
    target_date: date
    predicted_close: float
    actual_close: Optional[float] = None
    trend: str
    confidence: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AlertRuleCreate(BaseModel):
    ticker: str
    email: EmailStr
    threshold_percent: float = 2.0


class AlertRuleOut(AlertRuleCreate):
    id: int
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AnalyzeRequest(BaseModel):
    ticker: str
    period: str = "1y"   # yfinance period string, e.g. "6mo", "1y", "2y"


class AnalyzeResponse(BaseModel):
    ticker: str
    rows_fetched: int
    rows_saved: int
    message: str
