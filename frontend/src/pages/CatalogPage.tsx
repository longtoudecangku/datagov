import { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  App,
  Button,
  Card,
  Col,
  Descriptions,
  Empty,
  Form,
  Input,
  InputNumber,
  Modal,
  Popconfirm,
  Row,
  Select,
  Space,
  Table,
  Tag,
  Tree,
} from 'antd';
import type { TableColumnsType } from 'antd';
import { PlusOutlined, SyncOutlined, DeleteOutlined } from '@ant-design/icons';
import {
  listDataSources,
  createDataSource,
  deleteDataSource,
  syncDataSource,
  getCatalog,
} from '../api/datasource';
import { getTableDetail } from '../api/table';
import type { DataSource, CatalogSchema, TableDetail } from '../api/types';
import { mockDataSources, mockCatalog, mockTableDetail } from '../mock/data';

interface DataSourceFormValues {
  name: string;
  type: string;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
}

export default function CatalogPage() {
  const { message } = App.useApp();
  const [form] = Form.useForm<DataSourceFormValues>();

  const [dataSources, setDataSources] = useState<DataSource[]>([]);
  const [loading, setLoading] = useState(false);
  const [backendDown, setBackendDown] = useState(false);

  const [selectedDsId, setSelectedDsId] = useState<number | null>(null);
  const [selectedDsName, setSelectedDsName] = useState('');
  const [catalog, setCatalog] = useState<CatalogSchema[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(false);

  const [tableDetail, setTableDetail] = useState<TableDetail | null>(null);
  const [tableLoading, setTableLoading] = useState(false);

  const [modalOpen, setModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const loadDataSources = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listDataSources();
      setDataSources(data);
      setBackendDown(false);
    } catch {
      setDataSources(mockDataSources);
      setBackendDown(true);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDataSources();
  }, [loadDataSources]);

  const openCatalog = async (record: DataSource) => {
    setSelectedDsId(record.id);
    setSelectedDsName(record.name);
    setTableDetail(null);
    setCatalogLoading(true);
    try {
      const data = await getCatalog(record.id);
      setCatalog(data);
      setBackendDown(false);
    } catch {
      setCatalog(mockCatalog);
      setBackendDown(true);
    } finally {
      setCatalogLoading(false);
    }
  };

  const openTable = async (tableId: number) => {
    setTableLoading(true);
    try {
      const detail = await getTableDetail(tableId);
      setTableDetail(detail);
    } catch {
      setTableDetail(mockTableDetail);
    } finally {
      setTableLoading(false);
    }
  };

  const handleCreate = async () => {
    let values: DataSourceFormValues;
    try {
      values = await form.validateFields();
    } catch {
      return;
    }
    setSubmitting(true);
    try {
      await createDataSource(values);
      message.success('数据源创建成功');
      setModalOpen(false);
      form.resetFields();
      await loadDataSources();
    } catch {
      message.error('创建失败：请确认后端服务已启动');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await deleteDataSource(id);
      message.success('数据源已删除');
      if (selectedDsId === id) {
        setSelectedDsId(null);
        setSelectedDsName('');
        setCatalog([]);
        setTableDetail(null);
      }
      await loadDataSources();
    } catch {
      message.error('删除失败：请确认后端服务已启动');
    }
  };

  const handleSync = async (id: number) => {
    try {
      await syncDataSource(id);
      message.success('元数据采集任务已触发');
    } catch {
      message.warning('同步请求失败：请确认后端服务已启动');
    }
  };

  const columns: TableColumnsType<DataSource> = [
    { title: '名称', dataIndex: 'name', key: 'name' },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (v: string) => <Tag color="blue">{v}</Tag>,
    },
    {
      title: '连接地址',
      key: 'address',
      render: (_, record) => `${record.host}:${record.port}`,
    },
    { title: '数据库', dataIndex: 'database', key: 'database' },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (v: string) => {
        const online = v === 'online';
        return <Tag color={online ? 'green' : 'red'}>{online ? '在线' : '离线'}</Tag>;
      },
    },
    {
      title: '最近同步',
      dataIndex: 'last_sync_at',
      key: 'last_sync_at',
      render: (v: string | null) => v ?? '-',
    },
    {
      title: '操作',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button size="small" type="primary" onClick={() => openCatalog(record)}>
            查看目录
          </Button>
          <Button size="small" icon={<SyncOutlined />} onClick={() => handleSync(record.id)}>
            同步
          </Button>
          <Popconfirm title="确认删除该数据源？" onConfirm={() => handleDelete(record.id)}>
            <Button size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  const treeData = catalog.map((schema) => ({
    key: `schema-${schema.id}`,
    title: schema.name,
    children: schema.tables.map((t) => ({
      key: `table-${t.id}`,
      title: t.comment ? `${t.name}（${t.comment}）` : t.name,
      isLeaf: true,
    })),
  }));

  const columnColumns: TableColumnsType<TableDetail['columns'][number]> = [
    { title: '字段名', dataIndex: 'name', key: 'name' },
    { title: '类型', dataIndex: 'data_type', key: 'data_type' },
    {
      title: '可空',
      dataIndex: 'nullable',
      key: 'nullable',
      render: (v: boolean) => (v ? '是' : '否'),
    },
    {
      title: '主键',
      dataIndex: 'is_primary_key',
      key: 'is_primary_key',
      render: (v: boolean) => (v ? <Tag color="gold">主键</Tag> : ''),
    },
    {
      title: '说明',
      dataIndex: 'comment',
      key: 'comment',
      render: (v: string | undefined) => v ?? '-',
    },
  ];

  return (
    <div>
      {backendDown && (
        <Alert
          type="warning"
          showIcon
          message="后端服务未启动或请求失败，当前展示示例数据，相关操作将被优雅降级。"
          style={{ marginBottom: 16 }}
        />
      )}

      <Card
        title="数据源管理"
        style={{ marginBottom: 16 }}
        extra={
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
            新增数据源
          </Button>
        }
      >
        <Table<DataSource>
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={dataSources}
          pagination={false}
        />
      </Card>

      <Row gutter={16}>
        <Col span={8}>
          <Card title={selectedDsName ? `目录 · ${selectedDsName}` : '目录'} loading={catalogLoading}>
            {catalog.length === 0 ? (
              <Empty description={selectedDsId ? '该数据源暂无目录' : '点击数据源「查看目录」按钮'} />
            ) : (
              <Tree
                showLine
                defaultExpandAll
                treeData={treeData}
                onSelect={(keys) => {
                  const first = keys[0];
                  if (first === undefined) return;
                  const key = String(first);
                  if (key.startsWith('table-')) {
                    openTable(Number(key.slice('table-'.length)));
                  }
                }}
              />
            )}
          </Card>
        </Col>
        <Col span={16}>
          <Card title="表字段详情" loading={tableLoading}>
            {tableDetail ? (
              <>
                <Descriptions bordered size="small" column={3} style={{ marginBottom: 16 }}>
                  <Descriptions.Item label="表名">{tableDetail.name}</Descriptions.Item>
                  <Descriptions.Item label="类型">{tableDetail.type}</Descriptions.Item>
                  <Descriptions.Item label="说明">{tableDetail.comment ?? '-'}</Descriptions.Item>
                </Descriptions>
                <Table
                  rowKey="id"
                  size="small"
                  columns={columnColumns}
                  dataSource={tableDetail.columns}
                  pagination={false}
                />
              </>
            ) : (
              <Empty description="点击目录中的表查看字段详情" />
            )}
          </Card>
        </Col>
      </Row>

      <Modal
        title="新增数据源"
        open={modalOpen}
        onOk={handleCreate}
        onCancel={() => {
          setModalOpen(false);
          form.resetFields();
        }}
        confirmLoading={submitting}
      >
        <Form form={form} layout="vertical" initialValues={{ type: 'mysql', port: 3306 }}>
          <Form.Item name="name" label="名称" rules={[{ required: true, message: '请输入名称' }]}>
            <Input placeholder="例如：销售业务库" />
          </Form.Item>
          <Form.Item name="type" label="类型" rules={[{ required: true, message: '请选择类型' }]}>
            <Select
              options={[
                { value: 'mysql', label: 'MySQL' },
                { value: 'postgresql', label: 'PostgreSQL' },
                { value: 'hive', label: 'Hive' },
                { value: 'clickhouse', label: 'ClickHouse' },
              ]}
            />
          </Form.Item>
          <Row gutter={12}>
            <Col span={16}>
              <Form.Item name="host" label="主机" rules={[{ required: true, message: '请输入主机' }]}>
                <Input placeholder="例如：192.168.1.10" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="port" label="端口" rules={[{ required: true, message: '请输入端口' }]}>
                <InputNumber min={1} max={65535} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="database" label="数据库" rules={[{ required: true, message: '请输入数据库名' }]}>
            <Input placeholder="例如：sales" />
          </Form.Item>
          <Form.Item name="username" label="用户名">
            <Input placeholder="例如：root" />
          </Form.Item>
          <Form.Item name="password" label="密码">
            <Input.Password placeholder="数据库密码" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
