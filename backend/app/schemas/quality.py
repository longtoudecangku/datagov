"""数据质量相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class QualityRuleCreate(BaseModel):
    name: str
    table_id: int
    column_id: Optional[int] = None
    rule_type: str  # not_null / unique / range / regex / completeness / custom_sql
    params: Optional[dict[str, Any]] = None
    severity: Optional[str] = "warning"
    enabled: Optional[bool] = True


class QualityRuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    table_id: int
    column_id: Optional[int] = None
    rule_type: str
    params: Optional[dict[str, Any]] = None
    severity: Optional[str] = None
    enabled: Optional[bool] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class QualityCheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_id: int
    status: Optional[str] = None
    passed: Optional[bool] = None
    passed_count: Optional[int] = None
    failed_count: Optional[int] = None
    result: Optional[dict[str, Any]] = None
    executed_sql: Optional[str] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
