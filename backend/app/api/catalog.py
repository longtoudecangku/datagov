"""数据目录查询 API。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.meta import DataSource, Table
from app.schemas.meta import SchemaOut, TableDetail, TableOut

router = APIRouter(tags=["catalog"])


@router.get("/datasources/{ds_id}/catalog", response_model=list[SchemaOut])
def get_catalog(ds_id: int, db: Session = Depends(get_db)):
    ds = db.get(DataSource, ds_id)
    if ds is None:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return ds.schemas


@router.get("/tables", response_model=list[TableOut])
def list_tables(search: str = "", db: Session = Depends(get_db)):
    query = db.query(Table)
    if search:
        query = query.filter(Table.name.ilike(f"%{search}%"))
    return query.limit(100).all()


@router.get("/tables/{table_id}", response_model=TableDetail)
def get_table(table_id: int, db: Session = Depends(get_db)):
    table = db.get(Table, table_id)
    if table is None:
        raise HTTPException(status_code=404, detail="表不存在")
    return table
