"""数据质量引擎：在源数据源上执行检测 SQL，产出 QualityCheck 记录。"""
from datetime import datetime

from sqlalchemy import create_engine, text

from app.core.database import SessionLocal
from app.models.meta import Column, Table
from app.models.quality import QualityCheck, QualityRule
from app.services.metadata.collector import build_connection_url

# 需要绑定到具体字段的规则类型
COLUMN_BASED_RULE_TYPES = {"not_null", "unique", "range", "regex", "completeness"}


def run_rule(rule_id: int) -> QualityCheck:
    """执行指定质量规则，写入并返回一条 QualityCheck 记录。"""
    db = SessionLocal()
    try:
        rule = db.get(QualityRule, rule_id)
        if rule is None:
            raise ValueError(f"质量规则 {rule_id} 不存在")

        table: Table = rule.table
        if table is None:
            raise ValueError(f"规则「{rule.name}」关联的表不存在")

        schema = table.schema
        data_source = schema.data_source if schema is not None else None
        if data_source is None:
            raise ValueError(f"规则「{rule.name}」无法定位到数据源，请检查元数据采集")

        column: Column | None = rule.column
        if rule.rule_type in COLUMN_BASED_RULE_TYPES and column is None:
            raise ValueError(f"规则类型 {rule.rule_type} 需要指定 column_id")

        # 构造连接串：不支持的方言会在此抛清晰异常
        connection_url = build_connection_url(data_source)

        check = QualityCheck(rule_id=rule.id, status="running", started_at=datetime.utcnow())
        db.add(check)
        db.commit()
        db.refresh(check)

        try:
            engine = create_engine(connection_url)
            executed_sql, failed_count, passed_count, result = _execute_rule(
                engine, rule, table, column
            )
            check.status = "success"
            check.passed = failed_count == 0
            check.passed_count = passed_count
            check.failed_count = failed_count
            check.result = result
            check.executed_sql = executed_sql
        except Exception as exc:  # 执行期错误写入检测记录，便于追溯
            check.status = "failed"
            check.error_message = str(exc)
        finally:
            check.finished_at = datetime.utcnow()

        db.commit()
        db.refresh(check)
        return check
    finally:
        db.close()


def _quote(engine, name: str) -> str:
    """使用方言的 identifier_preparer 安全引用表/字段名。"""
    return engine.dialect.identifier_preparer.quote(name)


def _scalar(conn, sql: str, params: dict | None = None):
    value = conn.execute(text(sql), params or {}).scalar()
    return value


def _execute_rule(engine, rule: QualityRule, table: Table, column: Column | None):
    """按规则类型生成并执行检测 SQL，返回 (executed_sql, failed_count, passed_count, result)。"""
    rule_type = rule.rule_type
    params = rule.params or {}
    table_q = _quote(engine, table.name)

    with engine.connect() as conn:
        if rule_type == "custom_sql":
            sql = params.get("sql")
            if not sql:
                raise ValueError("custom_sql 规则缺少 params.sql")
            failed = _scalar(conn, sql)  # 取第一行第一列作为 failed 数
            failed = int(failed or 0)
            # custom_sql 无法得知总量，passed_count 置 0，明细见 result
            return sql, failed, 0, {"failed": failed}

        col_q = _quote(engine, column.name)

        if rule_type == "not_null":
            sql = f"SELECT COUNT(*) - COUNT({col_q}) AS failed FROM {table_q}"
            total = _scalar(conn, f"SELECT COUNT(*) FROM {table_q}") or 0
            failed = _scalar(conn, sql) or 0
            failed = int(failed)
            return sql, failed, total - failed, {"total": total, "null_count": failed}

        if rule_type == "unique":
            sql = f"SELECT COUNT(*) - COUNT(DISTINCT {col_q}) AS failed FROM {table_q}"
            total = _scalar(conn, f"SELECT COUNT(*) FROM {table_q}") or 0
            failed = _scalar(conn, sql) or 0
            failed = int(failed)
            return sql, failed, total - failed, {"total": total, "duplicate_count": failed}

        if rule_type == "range":
            conditions = []
            bindparams = {}
            if params.get("min") is not None:
                conditions.append(f"{col_q} < :min_val")
                bindparams["min_val"] = params["min"]
            if params.get("max") is not None:
                conditions.append(f"{col_q} > :max_val")
                bindparams["max_val"] = params["max"]
            if not conditions:
                raise ValueError("range 规则缺少 params.min 或 params.max")
            sql = f"SELECT COUNT(*) AS failed FROM {table_q} WHERE " + " OR ".join(conditions)
            total = _scalar(conn, f"SELECT COUNT(*) FROM {table_q}") or 0
            failed = _scalar(conn, sql, bindparams) or 0
            failed = int(failed)
            return sql, failed, total - failed, {"total": total, "out_of_range_count": failed}

        if rule_type == "completeness":
            # failed 为 NULL 比例，单独处理：另查总量与 NULL 数
            sql = f"SELECT (COUNT(*) - COUNT({col_q})) * 1.0 / COUNT(*) AS failed FROM {table_q}"
            total = _scalar(conn, f"SELECT COUNT(*) FROM {table_q}") or 0
            null_count = _scalar(conn, f"SELECT COUNT(*) - COUNT({col_q}) FROM {table_q}") or 0
            null_count = int(null_count)
            ratio = (null_count / total) if total else 0.0
            return sql, null_count, total - null_count, {
                "total": total, "null_count": null_count, "failed_ratio": ratio,
            }

        if rule_type == "regex":
            pattern = params.get("pattern")
            if not pattern:
                raise ValueError("regex 规则缺少 params.pattern")
            dialect = engine.dialect.name
            if dialect == "mysql":
                cond = f"NOT ({col_q} REGEXP :pattern)"
            elif dialect == "postgresql":
                cond = f"NOT ({col_q} ~ :pattern)"
            else:
                raise ValueError(f"当前数据源方言 {dialect} 不支持 regex 规则")
            sql = f"SELECT COUNT(*) AS failed FROM {table_q} WHERE {cond}"
            total = _scalar(conn, f"SELECT COUNT(*) FROM {table_q}") or 0
            failed = _scalar(conn, sql, {"pattern": pattern}) or 0
            failed = int(failed)
            return sql, failed, total - failed, {"total": total, "mismatch_count": failed}

        raise ValueError(f"暂不支持的规则类型: {rule_type}")
