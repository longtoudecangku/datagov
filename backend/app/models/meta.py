"""元数据模型：数据源 -> Schema -> 表 -> 字段 三级层级。"""
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, String,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    type = Column(String(50), nullable=False)  # mysql / postgresql / sqlite ...
    host = Column(String(255))
    port = Column(Integer)
    database = Column(String(255))
    username = Column(String(255))
    password = Column(String(255))  # TODO: 生产环境加密存储
    status = Column(String(50), default="unknown")  # unknown / syncing / ready / error
    last_sync_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    schemas = relationship("Schema", back_populates="data_source", cascade="all, delete-orphan")


class Schema(Base):
    __tablename__ = "schemas"

    id = Column(Integer, primary_key=True)
    data_source_id = Column(Integer, ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)

    data_source = relationship("DataSource", back_populates="schemas")
    tables = relationship("Table", back_populates="schema", cascade="all, delete-orphan")


class Table(Base):
    __tablename__ = "tables"

    id = Column(Integer, primary_key=True)
    schema_id = Column(Integer, ForeignKey("schemas.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), default="table")  # table / view
    comment = Column(String(1000))
    row_count = Column(Integer)
    size_bytes = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    schema = relationship("Schema", back_populates="tables")
    columns = relationship("Column", back_populates="table", cascade="all, delete-orphan")


class Column(Base):
    __tablename__ = "columns"

    id = Column(Integer, primary_key=True)
    table_id = Column(Integer, ForeignKey("tables.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    data_type = Column(String(255))
    nullable = Column(Boolean, default=True)
    is_primary_key = Column(Boolean, default=False)
    comment = Column(String(1000))
    position = Column(Integer)  # 字段顺序

    table = relationship("Table", back_populates="columns")
