"""元数据相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class DataSourceCreate(BaseModel):
    name: str
    type: str  # sqlite / postgresql / mysql
    host: Optional[str] = None
    port: Optional[int] = None
    database: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None


class DataSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: str
    host: Optional[str] = None
    port: Optional[int] = None
    database: Optional[str] = None
    username: Optional[str] = None
    status: Optional[str] = None
    last_sync_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


class ColumnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    data_type: Optional[str] = None
    nullable: Optional[bool] = None
    is_primary_key: Optional[bool] = None
    comment: Optional[str] = None
    position: Optional[int] = None


class TableOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: Optional[str] = None
    comment: Optional[str] = None
    row_count: Optional[int] = None
    size_bytes: Optional[int] = None


class TableDetail(TableOut):
    columns: List[ColumnOut] = []


class SchemaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    tables: List[TableOut] = []
