export interface DataSource {
  id: number;
  name: string;
  type: string;
  host: string;
  port: number;
  database: string;
  username: string;
  status: string;
  last_sync_at?: string | null;
  created_at?: string;
}

export interface DataSourceCreatePayload {
  name: string;
  type: string;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
}

export interface CatalogTable {
  id: number;
  name: string;
  type: string;
  comment?: string;
  row_count?: number;
}

export interface CatalogSchema {
  id: number;
  name: string;
  tables: CatalogTable[];
}

export interface TableColumn {
  id: number;
  name: string;
  data_type: string;
  nullable: boolean;
  is_primary_key: boolean;
  comment?: string;
}

export interface TableDetail {
  id: number;
  name: string;
  type: string;
  comment?: string;
  columns: TableColumn[];
}

export interface TableSummary {
  id: number;
  name: string;
  type: string;
  comment?: string;
  row_count?: number;
  size_bytes?: number;
}
