import type { DataSource, CatalogSchema, TableDetail, TableSummary } from '../api/types';

// 后端未启动时的降级示例数据
export const mockDataSources: DataSource[] = [
  {
    id: 1,
    name: '销售业务库',
    type: 'mysql',
    host: '192.168.1.10',
    port: 3306,
    database: 'sales',
    username: 'root',
    status: 'online',
    last_sync_at: '2026-12-24 09:30:00',
    created_at: '2026-12-01 10:00:00',
  },
  {
    id: 2,
    name: '数据仓库',
    type: 'hive',
    host: '192.168.1.20',
    port: 10000,
    database: 'dw',
    username: 'hive',
    status: 'offline',
    last_sync_at: null,
    created_at: '2026-12-02 10:00:00',
  },
];

export const mockCatalog: CatalogSchema[] = [
  {
    id: 1,
    name: 'public',
    tables: [
      { id: 101, name: 'orders', type: 'table', comment: '订单表', row_count: 128000 },
      { id: 102, name: 'users', type: 'table', comment: '用户表', row_count: 45000 },
      { id: 103, name: 'products', type: 'table', comment: '商品表', row_count: 3200 },
    ],
  },
  {
    id: 2,
    name: 'report',
    tables: [
      { id: 201, name: 'daily_sales', type: 'view', comment: '每日销售视图', row_count: 365 },
    ],
  },
];

export const mockTableDetail: TableDetail = {
  id: 101,
  name: 'orders',
  type: 'table',
  comment: '订单表',
  columns: [
    { id: 1, name: 'id', data_type: 'bigint', nullable: false, is_primary_key: true, comment: '主键' },
    { id: 2, name: 'user_id', data_type: 'bigint', nullable: false, is_primary_key: false, comment: '用户ID' },
    { id: 3, name: 'amount', data_type: 'decimal(10,2)', nullable: false, is_primary_key: false, comment: '订单金额' },
    { id: 4, name: 'status', data_type: 'varchar(20)', nullable: false, is_primary_key: false, comment: '订单状态' },
    { id: 5, name: 'created_at', data_type: 'datetime', nullable: false, is_primary_key: false, comment: '创建时间' },
    { id: 6, name: 'remark', data_type: 'varchar(255)', nullable: true, is_primary_key: false, comment: '备注' },
  ],
};

export const mockTables: TableSummary[] = [
  { id: 101, name: 'orders', type: 'table', comment: '订单表', row_count: 128000, size_bytes: 67108864 },
  { id: 102, name: 'users', type: 'table', comment: '用户表', row_count: 45000, size_bytes: 20971520 },
  { id: 103, name: 'products', type: 'table', comment: '商品表', row_count: 3200, size_bytes: 1048576 },
];
