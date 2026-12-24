"""数据资产 API：资产登记、成本归集、估值。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.asset import DataAsset, AssetCost, AssetValuation
from app.schemas import asset as asset_schemas
from app.services.asset.valuation import cost_approach_value

router = APIRouter(prefix="/assets", tags=["assets"])


@router.post("", response_model=asset_schemas.AssetOut, status_code=201)
def create_asset(payload: asset_schemas.AssetCreate, db: Session = Depends(get_db)):
    asset = DataAsset(**payload.model_dump())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.get("", response_model=list[asset_schemas.AssetOut])
def list_assets(db: Session = Depends(get_db)):
    return db.query(DataAsset).order_by(DataAsset.id).all()


@router.get("/{asset_id}", response_model=asset_schemas.AssetOut)
def get_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(DataAsset, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="资产不存在")
    return asset


@router.delete("/{asset_id}")
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.get(DataAsset, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="资产不存在")
    db.delete(asset)
    db.commit()
    return {"ok": True}


@router.post("/{asset_id}/costs", response_model=asset_schemas.AssetCostOut, status_code=201)
def add_cost(asset_id: int, payload: asset_schemas.AssetCostCreate, db: Session = Depends(get_db)):
    if db.get(DataAsset, asset_id) is None:
        raise HTTPException(status_code=404, detail="资产不存在")
    cost = AssetCost(asset_id=asset_id, **payload.model_dump())
    db.add(cost)
    db.commit()
    db.refresh(cost)
    return cost


@router.post("/{asset_id}/valuations", response_model=asset_schemas.AssetValuationOut, status_code=201)
def add_valuation(asset_id: int, payload: asset_schemas.AssetValuationCreate, db: Session = Depends(get_db)):
    if db.get(DataAsset, asset_id) is None:
        raise HTTPException(status_code=404, detail="资产不存在")

    value = payload.value
    if payload.method == "cost":
        # 成本法：自动汇总该资产全部成本
        value = cost_approach_value(db, asset_id)
    if value is None:
        raise HTTPException(status_code=400, detail="请提供估值金额")

    valuation = AssetValuation(
        asset_id=asset_id,
        method=payload.method,
        value=value,
        params=payload.params or {},
        note=payload.note,
    )
    db.add(valuation)
    db.commit()
    db.refresh(valuation)
    return valuation
