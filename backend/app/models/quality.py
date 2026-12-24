"""数据质量模型：规则定义与检测记录。"""
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base

# 支持的规则类型
RULE_TYPES = ("not_null", "unique", "range", "regex", "completeness", "custom_sql")


class QualityRule(Base):
    __tablename__ = "quality_rules"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    table_id = Column(Integer, ForeignKey("tables.id", ondelete="CASCADE"), nullable=False, index=True)
    column_id = Column(Integer, ForeignKey("columns.id", ondelete="CASCADE"), nullable=True, index=True)
    rule_type = Column(String(50), nullable=False)  # 见 RULE_TYPES
    params = Column(JSON, default=dict)  # 规则参数，如 range: {"min": 0, "max": 100}
    severity = Column(String(20), default="warning")  # info / warning / error
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    table = relationship("Table")
    column = relationship("Column")
    checks = relationship("QualityCheck", back_populates="rule", cascade="all, delete-orphan")


class QualityCheck(Base):
    __tablename__ = "quality_checks"

    id = Column(Integer, primary_key=True)
    rule_id = Column(Integer, ForeignKey("quality_rules.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(20), default="running")  # running / success / failed
    passed = Column(Boolean)  # 本次检测是否通过
    passed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    result = Column(JSON, default=dict)  # 明细结果，如失败样本
    executed_sql = Column(Text)  # 实际执行的检测 SQL
    error_message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime)

    rule = relationship("QualityRule", back_populates="checks")
