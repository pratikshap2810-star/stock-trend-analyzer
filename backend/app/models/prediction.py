"""
Prediction: stores each LSTM forecast run so the dashboard can show
prediction history and you can measure model accuracy over time.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Date
from datetime import datetime, timezone
from app.database.db import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), index=True, nullable=False)

    # The date the prediction is FOR (usually next trading day)
    target_date = Column(Date, nullable=False)

    predicted_close = Column(Float, nullable=False)
    actual_close = Column(Float, nullable=True)  # filled in later once known

    trend = Column(String(10), nullable=False)   # "UP" or "DOWN"
    confidence = Column(Float, nullable=True)     # 0-1, optional

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
