import { Alert, App, Button, Card, Table, Tag } from 'antd';
import type { TableColumnsType } from 'antd';
import { PlusOutlined } from '@ant-design/icons';

interface Asset {
  id: number;
  name: string;
  type: string;
  domain: string;
  owner: string;
  heat: string;
  created_at: string;
}

const assetData: Asset[] = [
  { id: 1, name: 'orders', type: '表', domain: '销售域', owner: '张三', heat: '高', created_at: '2026-12-01' },
  { id: 2, name: 'users', type: '表', domain: '用户域', owner: '李四', heat: '高', created_at: '2026-12-01' },
  { id: 3, name: 'products', type: '表', domain: '商品域', owner: '王五', heat: '中', created_at: '2026-12-02' },
  { id: 4, name: 'daily_sales', type: '视图', domain: '销售域', owner: '张三', heat: '低', created_at: '2026-12-03' },
];

export default function AssetsPage() {
  const { message } = App.useApp();

  const columns: TableColumnsType<Asset> = [
    { title: '资产名称', dataIndex: 'name' },
    { title: '类型', dataIndex: 'type', render: (v: string) => <Tag color="blue">{v}</Tag> },
    { title: '业务域', dataIndex: 'domain' },
    { title: '负责人', dataIndex: 'owner' },
    {
      title: '热度',
      dataIndex: 'heat',
      render: (v: string) => (
        <Tag color={v === '高' ? 'red' : v === '中' ? 'orange' : 'default'}>{v}</Tag>
      ),
    },
    { title: '创建时间', dataIndex: 'created_at' },
  ];

  return (
    <Card
      title="数据资产"
      extra={
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => message.info('新增资产功能建设中，敬请期待')}
        >
          新增资产
        </Button>
      }
    >
      <Alert
        type="info"
        showIcon
        message="数据资产页面为占位实现，资产列表为本地示例数据。"
        style={{ marginBottom: 16 }}
      />
      <Table rowKey="id" columns={columns} dataSource={assetData} pagination={{ pageSize: 10 }} />
    </Card>
  );
}
