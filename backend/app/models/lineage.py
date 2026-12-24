"""数据血缘模型：表级/字段级血缘边。"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text

from app.core.database import Base


class LineageEdge(Base):
    __tablename__ = "lineage_edges"

    id = Column(Integer, primary_key=True)
    # 上游 -> 下游
    source_table_id = Column(Integer, ForeignKey("tables.id", ondelete="CASCADE"), nullable=False, index=True)
    target_table_id = Column(Integer, ForeignKey("tables.id", ondelete="CASCADE"), nullable=False, index=True)
    # 可选字段级血缘
    source_column_id = Column(Integer, ForeignKey("columns.id", ondelete="CASCADE"), nullable=True)
    target_column_id = Column(Integer, ForeignKey("columns.id", ondelete="CASCADE"), nullable=True)

    transform_type = Column(String(50))  # direct / select / join / aggregate ...
    expression = Column(Text)  # 转换表达式，如 t1.a + t2.b
    confidence = Column(Float, default=1.0)  # 解析置信度 0~1
    created_at = Column(DateTime, default=datetime.utcnow)
