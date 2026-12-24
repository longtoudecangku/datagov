"""元数据采集器：连接外部数据源，采集 schema/表/字段 到本地元数据模型。"""
from datetime import datetime

from sqlalchemy import create_engine, inspect

from app.core.database import SessionLocal
from app.models.meta import DataSource, Schema, Table, Column

# 需要跳过的系统 schema
SYSTEM_SCHEMAS = {
    "information_schema", "mysql", "performance_schema", "sys",
    "pg_catalog", "pg_toast",
}


def build_connection_url(ds: DataSource) -> str:
    """根据数据源类型构造 SQLAlchemy 连接串。"""
    if ds.type == "sqlite":
        return f"sqlite:///{ds.database}"
    if ds.type == "postgresql":
        return f"postgresql+psycopg2://{ds.username}:{ds.password}@{ds.host}:{ds.port}/{ds.database}"
    if ds.type == "mysql":
        return f"mysql+pymysql://{ds.username}:{ds.password}@{ds.host}:{ds.port}/{ds.database}"
    raise ValueError(f"暂不支持的数据源类型: {ds.type}")


def _collect_columns(insp, table: Table, table_name: str, schema_name: str) -> int:
    """采集某张表的字段，返回字段数量。"""
    pk_cols = set()
    try:
        pk = insp.get_pk_constraint(table_name, schema=schema_name)
        pk_cols = set(pk.get("constrained_columns") or [])
    except Exception:
        pass

    count = 0
    for position, col in enumerate(insp.get_columns(table_name, schema=schema_name), start=1):
        column = Column(
            table_id=table.id,
            name=col["name"],
            data_type=str(col.get("type") or ""),
            nullable=bool(col.get("nullable", True)),
            is_primary_key=col["name"] in pk_cols,
            comment=col.get("comment"),
            position=position,
        )
        table.columns.append(column)
        count += 1
    return count


def collect_metadata(ds_id: int) -> dict:
    """采集指定数据源的元数据，返回统计信息。"""
    db = SessionLocal()
    try:
        ds = db.get(DataSource, ds_id)
        if ds is None:
            raise ValueError(f"数据源 {ds_id} 不存在")

        ds.status = "syncing"
        db.commit()

        try:
            engine = create_engine(build_connection_url(ds), pool_pre_ping=True)
            insp = inspect(engine)
        except Exception as e:
            ds.status = "error"
            db.commit()
            raise RuntimeError(f"连接数据源失败: {e}") from e

        # 清空旧元数据（ORM 级联删除表与字段）
        for schema in list(ds.schemas):
            db.delete(schema)
        db.flush()

        schema_count = table_count = column_count = 0
        for schema_name in insp.get_schema_names():
            if schema_name in SYSTEM_SCHEMAS:
                continue
            schema = Schema(data_source_id=ds.id, name=schema_name)
            db.add(schema)
            db.flush()
            schema_count += 1

            for table_name in insp.get_table_names(schema=schema_name):
                table = Table(schema_id=schema.id, name=table_name, type="table")
                db.add(table)
                db.flush()
                table_count += 1
                column_count += _collect_columns(insp, table, table_name, schema_name)

            for view_name in insp.get_view_names(schema=schema_name):
                table = Table(schema_id=schema.id, name=view_name, type="view")
                db.add(table)
                db.flush()
                table_count += 1
                column_count += _collect_columns(insp, table, view_name, schema_name)

        ds.status = "ready"
        ds.last_sync_at = datetime.utcnow()
        db.commit()

        return {
            "schema_count": schema_count,
            "table_count": table_count,
            "column_count": column_count,
        }
    finally:
        db.close()
