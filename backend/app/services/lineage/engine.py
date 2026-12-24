"""SQL 血缘引擎：解析 SQL 提取表级血缘，写入 LineageEdge。"""
import sqlglot
from sqlglot import exp

from app.core.database import SessionLocal
from app.models.lineage import LineageEdge
from app.models.meta import Table


def parse_sql(sql_text: str, target_table_id: int) -> dict:
    """解析 SQL 文本，提取来源表并写入表级血缘边。

    返回 {"source_tables": [...], "edge_count": 新增边数, "unmatched": [...]}。
    """
    db = SessionLocal()
    try:
        target = db.get(Table, target_table_id)
        if target is None:
            raise ValueError(f"目标表 {target_table_id} 不存在")

        try:
            statements = sqlglot.parse(sql_text, read="mysql")
        except Exception:
            statements = sqlglot.parse(sql_text)

        target_name = (target.name or "").lower()
        source_names: list[str] = []
        for stmt in statements:
            insert_targets = _insert_targets(stmt)
            for table_node in stmt.find_all(exp.Table):
                name = table_node.name
                if not name:
                    continue
                lowered = name.lower()
                # 排除 INSERT 的目标表以及血缘目标表自身（写入方不是来源）
                if lowered in insert_targets:
                    continue
                if target_name and lowered == target_name:
                    continue
                if name not in source_names:
                    source_names.append(name)

        matched: list[str] = []
        unmatched: list[str] = []
        edge_count = 0
        for name in source_names:
            source_table = db.query(Table).filter(Table.name.ilike(name)).first()
            if source_table is None:
                unmatched.append(name)
                continue
            matched.append(name)
            # 相同边已存在则跳过（去重）
            exists = (
                db.query(LineageEdge)
                .filter(
                    LineageEdge.source_table_id == source_table.id,
                    LineageEdge.target_table_id == target_table_id,
                )
                .first()
            )
            if exists is None:
                db.add(
                    LineageEdge(
                        source_table_id=source_table.id,
                        target_table_id=target_table_id,
                        transform_type="direct",
                        confidence=1.0,
                    )
                )
                edge_count += 1

        db.commit()
        return {
            "source_tables": matched,
            "edge_count": edge_count,
            "unmatched": unmatched,
        }
    finally:
        db.close()


def _insert_targets(stmt) -> set[str]:
    """提取 INSERT 语句的目标表名（小写集合），用于排除写入方。"""
    targets: set[str] = set()
    if isinstance(stmt, exp.Insert):
        target_table = stmt.this
        if getattr(target_table, "name", None):
            targets.add(target_table.name.lower())
    return targets
