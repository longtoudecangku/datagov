"""数据质量规则 API。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.quality import QualityCheck, QualityRule
from app.schemas.quality import QualityCheckOut, QualityRuleCreate, QualityRuleOut
from app.services.quality.engine import run_rule

router = APIRouter(prefix="/rules", tags=["quality"])


@router.post("", response_model=QualityRuleOut, status_code=201)
def create_rule(payload: QualityRuleCreate, db: Session = Depends(get_db)):
    rule = QualityRule(**payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.get("", response_model=list[QualityRuleOut])
def list_rules(table_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(QualityRule)
    if table_id is not None:
        query = query.filter(QualityRule.table_id == table_id)
    return query.order_by(QualityRule.id).all()


@router.delete("/{rule_id}")
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.get(QualityRule, rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail="规则不存在")
    db.delete(rule)
    db.commit()
    return {"ok": True}


@router.post("/{rule_id}/run", response_model=QualityCheckOut)
def run_rule_endpoint(rule_id: int):
    try:
        return run_rule(rule_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"检测失败: {exc}")


@router.get("/{rule_id}/checks", response_model=list[QualityCheckOut])
def list_checks(rule_id: int, db: Session = Depends(get_db)):
    rule = db.get(QualityRule, rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail="规则不存在")
    return (
        db.query(QualityCheck)
        .filter(QualityCheck.rule_id == rule_id)
        .order_by(QualityCheck.id.desc())
        .all()
    )
