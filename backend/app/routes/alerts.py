from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.models.alert import AlertRule
from app.schemas import AlertRuleCreate, AlertRuleOut

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.post("/", response_model=AlertRuleOut)
def create_alert_rule(payload: AlertRuleCreate, db: Session = Depends(get_db)):
    rule = AlertRule(
        ticker=payload.ticker.upper().strip(),
        email=payload.email,
        threshold_percent=payload.threshold_percent,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/", response_model=List[AlertRuleOut])
def list_alert_rules(db: Session = Depends(get_db)):
    return db.query(AlertRule).all()


@router.delete("/{rule_id}")
def deactivate_alert_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Alert rule not found")
    rule.active = False
    db.commit()
    return {"message": f"Alert rule {rule_id} deactivated"}
