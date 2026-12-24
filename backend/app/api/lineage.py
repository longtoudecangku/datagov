"""数据血缘 API。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lineage import LineageEdge
from app.models.meta import Table
from app.schemas.lineage import (
    LineageGraph,
    LineageGraphEdge,
    LineageGraphNode,
    LineageParseRequest,
    LineageParseResult,
)
from app.services.lineage.engine import parse_sql

router = APIRouter(prefix="/lineage", tags=["lineage"])


@router.post("/parse", response_model=LineageParseResult)
def parse_lineage(payload: LineageParseRequest):
    try:
        return parse_sql(payload.sql, payload.target_table_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/graph", response_model=LineageGraph)
def get_graph(table_id: int, db: Session = Depends(get_db)):
    table = db.get(Table, table_id)
    if table is None:
        raise HTTPException(status_code=404, detail="表不存在")

    edges = (
        db.query(LineageEdge)
        .filter(
            (LineageEdge.source_table_id == table_id)
            | (LineageEdge.target_table_id == table_id)
        )
        .all()
    )

    node_ids = {table_id}
    for edge in edges:
        node_ids.add(edge.source_table_id)
        node_ids.add(edge.target_table_id)

    tables = db.query(Table).filter(Table.id.in_(node_ids)).all() if node_ids else []
    nodes = [LineageGraphNode(id=t.id, name=t.name, type=t.type) for t in tables]
    graph_edges = [
        LineageGraphEdge(source=e.source_table_id, target=e.target_table_id, transform_type=e.transform_type)
        for e in edges
    ]
    return LineageGraph(nodes=nodes, edges=graph_edges)
