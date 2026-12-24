import client from './client';
import type { TableSummary, TableDetail } from './types';

export async function searchTables(search?: string): Promise<TableSummary[]> {
  const { data } = await client.get<TableSummary[]>('/tables', {
    params: search ? { search } : {},
  });
  return data;
}

export async function getTableDetail(id: number): Promise<TableDetail> {
  const { data } = await client.get<TableDetail>(`/tables/${id}`);
  return data;
}
