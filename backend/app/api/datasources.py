"""数据源管理 API。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.meta import DataSource
from app.schemas.meta import DataSourceCreate, DataSourceOut
from app.services.metadata.collector import collect_metadata

router = APIRouter(prefix="/datasources", tags=["datasources"])


@router.post("", response_model=DataSourceOut, status_code=201)
def create_datasource(payload: DataSourceCreate, db: Session = Depends(get_db)):
    ds = DataSource(**payload.model_dump())
    db.add(ds)
    db.commit()
    db.refresh(ds)
    return ds


@router.get("", response_model=list[DataSourceOut])
def list_datasources(db: Session = Depends(get_db)):
    return db.query(DataSource).order_by(DataSource.id).all()


@router.get("/{ds_id}", response_model=DataSourceOut)
def get_datasource(ds_id: int, db: Session = Depends(get_db)):
    ds = db.get(DataSource, ds_id)
    if ds is None:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return ds


@router.delete("/{ds_id}")
def delete_datasource(ds_id: int, db: Session = Depends(get_db)):
    ds = db.get(DataSource, ds_id)
    if ds is None:
        raise HTTPException(status_code=404, detail="数据源不存在")
    db.delete(ds)
    db.commit()
    return {"ok": True}


@router.post("/{ds_id}/sync")
def sync_datasource(ds_id: int, db: Session = Depends(get_db)):
    ds = db.get(DataSource, ds_id)
    if ds is None:
        raise HTTPException(status_code=404, detail="数据源不存在")
    try:
        stats = collect_metadata(ds_id)
        return {"status": "ready", **stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"采集失败: {e}")
