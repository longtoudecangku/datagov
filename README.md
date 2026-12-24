# DataGov — 数据治理平台

数据治理工具软件代码管理仓库。

面向企业的数据治理软件工具，覆盖元数据管理、数据资产目录、数据质量、数据血缘、数据资产入表/估值。

## 技术栈

- 后端：Python 3.11 + FastAPI + SQLAlchemy 2.0 + Pydantic v2
- 数据库：SQLite（开发）/ PostgreSQL（生产）
- 血缘解析：sqlglot
- 前端：React 18 + TypeScript + Ant Design + AntV G6

## MVP 路线图

- **M1** 元数据采集 + 数据资产目录
- **M2** 数据质量（规则 → 检测 → 评分 → 报告）
- **M3** 数据血缘（SQL 解析 → 表级/字段级血缘 → 图可视化）
- **M4** 数据资产入表 / 估值（盘点 → 成本归集 → 估值 → 报表）

## 快速开始

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

打开 http://127.0.0.1:8000/docs 查看 API 文档。

## 目录结构

```
datagov/
├── backend/          # FastAPI 后端
│   └── app/
│       ├── core/     # 配置、数据库
│       ├── models/   # SQLAlchemy 数据模型
│       ├── schemas/  # Pydantic 请求/响应模型
│       ├── api/      # REST 路由
│       └── services/ # 采集、质量、血缘、资产 业务逻辑
├── frontend/         # React 前端
└── docs/             # 文档
```
