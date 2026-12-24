"""数据资产模型：资产登记、成本归集、估值。"""
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class DataAsset(Base):
    __tablename__ = "data_assets"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    table_id = Column(Integer, ForeignKey("tables.id", ondelete="SET NULL"), nullable=True, index=True)
    asset_type = Column(String(50), default="dataset")  # dataset / table / api ...
    owner = Column(String(255))  # 归属部门/责任人
    description = Column(Text)
    business_value = Column(Numeric(18, 2))  # 业务价值参考值
    status = Column(String(20), default="registered")  # registered / valued / on_sale
    registered_at = Column(DateTime, default=datetime.utcnow)

    table = relationship("Table")
    costs = relationship("AssetCost", back_populates="asset", cascade="all, delete-orphan")
    valuations = relationship("AssetValuation", back_populates="asset", cascade="all, delete-orphan")


class AssetCost(Base):
    __tablename__ = "asset_costs"

    id = Column(Integer, primary_key=True)
    asset_id = Column(Integer, ForeignKey("data_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    cost_type = Column(String(50))  # storage / compute / labor / platform ...
    amount = Column(Numeric(18, 2), nullable=False, default=0)
    period = Column(String(50))  # 成本期间，如 2026-12
    note = Column(String(500))

    asset = relationship("DataAsset", back_populates="costs")


class AssetValuation(Base):
    __tablename__ = "asset_valuations"

    id = Column(Integer, primary_key=True)
    asset_id = Column(Integer, ForeignKey("data_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    method = Column(String(50), nullable=False)  # cost / market / income
    value = Column(Numeric(18, 2), nullable=False)
    params = Column(JSON, default=dict)  # 估值参数
    note = Column(String(500))
    valued_at = Column(DateTime, default=datetime.utcnow)

    asset = relationship("DataAsset", back_populates="valuations")
