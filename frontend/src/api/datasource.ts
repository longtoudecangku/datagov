import client from './client';
import type { DataSource, DataSourceCreatePayload, CatalogSchema } from './types';

export async function listDataSources(): Promise<DataSource[]> {
  const { data } = await client.get<DataSource[]>('/datasources');
  return data;
}

export async function createDataSource(payload: DataSourceCreatePayload): Promise<DataSource> {
  const { data } = await client.post<DataSource>('/datasources', payload);
  return data;
}

export async function deleteDataSource(id: number): Promise<void> {
  await client.delete(`/datasources/${id}`);
}

export async function syncDataSource(id: number): Promise<void> {
  await client.post(`/datasources/${id}/sync`);
}

export async function getCatalog(id: number): Promise<CatalogSchema[]> {
  const { data } = await client.get<CatalogSchema[]>(`/datasources/${id}/catalog`);
  return data;
}
