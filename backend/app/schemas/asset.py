"""数据资产相关的 Pydantic 模型。"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class AssetCreate(BaseModel):
    name: str
    table_id: Optional[int] = None
    asset_type: str = "dataset"
    owner: Optional[str] = None
    description: Optional[str] = None
    business_value: Optional[float] = None


class AssetCostCreate(BaseModel):
    cost_type: str  # storage / compute / labor / platform ...
    amount: float
    period: Optional[str] = None
    note: Optional[str] = None


class AssetValuationCreate(BaseModel):
    method: str  # cost / market / income
    value: Optional[float] = None  # cost 法会自动汇总成本，可不传
    params: Optional[dict] = None
    note: Optional[str] = None


class AssetCostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cost_type: str
    amount: float
    period: Optional[str] = None
    note: Optional[str] = None


class AssetValuationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    method: str
    value: float
    params: Optional[dict] = None
    note: Optional[str] = None
    valued_at: Optional[datetime] = None


class AssetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    table_id: Optional[int] = None
    asset_type: str
    owner: Optional[str] = None
    description: Optional[str] = None
    business_value: Optional[float] = None
    status: str
    registered_at: Optional[datetime] = None
    costs: List[AssetCostOut] = []
    valuations: List[AssetValuationOut] = []
