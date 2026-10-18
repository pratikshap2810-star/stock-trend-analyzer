"""
Alert: user-configured trigger conditions (e.g. "email me if AAPL
predicted to drop >2%") plus a log of alerts that have already fired,
so we never spam the same alert twice for the same day.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from datetime import datetime, timezone
from app.database.db import Base


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), index=True, nullable=False)
    email = Column(String(255), nullable=False)

    # Fire when predicted % change exceeds this threshold (absolute value)
    threshold_percent = Column(Float, default=2.0)
    active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class AlertLog(Base):
    __tablename__ = "alert_logs"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, index=True, nullable=False)
    ticker = Column(String(20), nullable=False)
    message = Column(String(500), nullable=False)
    sent_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    success = Column(Boolean, default=False)
