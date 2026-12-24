"""数据血缘相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class LineageParseRequest(BaseModel):
    sql: str
    target_table_id: int


class LineageParseResult(BaseModel):
    source_tables: list[str] = []
    edge_count: int = 0
    unmatched: list[str] = []


class LineageEdgeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_table_id: int
    target_table_id: int
    source_column_id: Optional[int] = None
    target_column_id: Optional[int] = None
    transform_type: Optional[str] = None
    expression: Optional[str] = None
    confidence: Optional[float] = None
    created_at: Optional[datetime] = None


class LineageGraphNode(BaseModel):
    id: int
    name: str
    type: Optional[str] = None


class LineageGraphEdge(BaseModel):
    source: int
    target: int
    transform_type: Optional[str] = None


class LineageGraph(BaseModel):
    nodes: list[LineageGraphNode] = []
    edges: list[LineageGraphEdge] = []
