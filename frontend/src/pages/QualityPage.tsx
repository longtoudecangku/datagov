import { Alert, Button, Card, Col, Row, Statistic, Table, Tag } from 'antd';
import type { TableColumnsType } from 'antd';
import { PlusOutlined } from '@ant-design/icons';

interface QualityRule {
  id: number;
  name: string;
  target_table: string;
  rule_type: string;
  enabled: boolean;
  last_result: '通过' | '未通过' | '未执行';
  last_run_at: string;
}

interface QualityResult {
  id: number;
  rule_name: string;
  table_name: string;
  result: '通过' | '未通过';
  failed_rows: number;
  run_at: string;
}

const ruleData: QualityRule[] = [
  { id: 1, name: '订单金额非空检查', target_table: 'orders', rule_type: '非空校验', enabled: true, last_result: '通过', last_run_at: '2026-12-24 09:00' },
  { id: 2, name: '用户邮箱格式检查', target_table: 'users', rule_type: '格式校验', enabled: true, last_result: '未通过', last_run_at: '2026-12-24 09:05' },
  { id: 3, name: '订单状态枚举检查', target_table: 'orders', rule_type: '枚举校验', enabled: false, last_result: '未执行', last_run_at: '-' },
  { id: 4, name: '商品价格范围检查', target_table: 'products', rule_type: '范围校验', enabled: true, last_result: '通过', last_run_at: '2026-12-24 09:10' },
];

const resultData: QualityResult[] = [
  { id: 1, rule_name: '订单金额非空检查', table_name: 'orders', result: '通过', failed_rows: 0, run_at: '2026-12-24 09:00' },
  { id: 2, rule_name: '用户邮箱格式检查', table_name: 'users', result: '未通过', failed_rows: 23, run_at: '2026-12-24 09:05' },
  { id: 3, rule_name: '商品价格范围检查', table_name: 'products', result: '通过', failed_rows: 0, run_at: '2026-12-24 09:10' },
];

export default function QualityPage() {
  const ruleColumns: TableColumnsType<QualityRule> = [
    { title: '规则名称', dataIndex: 'name' },
    { title: '目标表', dataIndex: 'target_table' },
    { title: '规则类型', dataIndex: 'rule_type', render: (v: string) => <Tag>{v}</Tag> },
    {
      title: '状态',
      dataIndex: 'enabled',
      render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '已启用' : '已停用'}</Tag>,
    },
    {
      title: '最近结果',
      dataIndex: 'last_result',
      render: (v: QualityRule['last_result']) => (
        <Tag color={v === '通过' ? 'green' : v === '未通过' ? 'red' : 'default'}>{v}</Tag>
      ),
    },
    { title: '最近执行时间', dataIndex: 'last_run_at' },
  ];

  const resultColumns: TableColumnsType<QualityResult> = [
    { title: '规则', dataIndex: 'rule_name' },
    { title: '表', dataIndex: 'table_name' },
    {
      title: '结果',
      dataIndex: 'result',
      render: (v: QualityResult['result']) => <Tag color={v === '通过' ? 'green' : 'red'}>{v}</Tag>,
    },
    { title: '失败行数', dataIndex: 'failed_rows' },
    { title: '执行时间', dataIndex: 'run_at' },
  ];

  return (
    <div>
      <Alert
        type="info"
        showIcon
        message="数据质量页面为占位实现，规则与结果均为本地示例数据。"
        style={{ marginBottom: 16 }}
      />
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card>
            <Statistic title="规则总数" value={ruleData.length} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="已启用规则" value={ruleData.filter((r) => r.enabled).length} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="今日检测" value={resultData.length} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="未通过"
              value={resultData.filter((r) => r.result === '未通过').length}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
      </Row>
      <Row gutter={16}>
        <Col span={12}>
          <Card
            title="质量规则"
            extra={
              <Button size="small" icon={<PlusOutlined />}>
                新增规则
              </Button>
            }
          >
            <Table rowKey="id" size="small" columns={ruleColumns} dataSource={ruleData} pagination={false} />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="检测结果">
            <Table rowKey="id" size="small" columns={resultColumns} dataSource={resultData} pagination={false} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
