"""数据资产估值逻辑。"""
from sqlalchemy import func

from app.models.asset import AssetCost


def cost_approach_value(db, asset_id: int) -> float:
    """成本法：汇总资产的全部已归集成本。"""
    total = db.query(func.coalesce(func.sum(AssetCost.amount), 0)).filter(
        AssetCost.asset_id == asset_id
    ).scalar()
    return float(total or 0)
