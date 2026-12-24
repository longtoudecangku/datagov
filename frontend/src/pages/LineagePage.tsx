import { useEffect, useRef } from 'react';
import { Graph } from '@antv/g6';
import { Alert, Card } from 'antd';

export default function LineagePage() {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const graph = new Graph({
      container,
      width: container.clientWidth || 800,
      height: 520,
      autoFit: 'view',
      data: {
        nodes: [
          { id: 'src-orders', data: { label: 'orders 订单表' } },
          { id: 'src-users', data: { label: 'users 用户表' } },
          { id: 'src-payments', data: { label: 'payments 支付表' } },
          { id: 'dwd-order-user', data: { label: 'dwd_order_user 明细表' } },
          { id: 'ads-user-amount', data: { label: 'ads_user_amount 汇总表' } },
        ],
        edges: [
          { id: 'e1', source: 'src-orders', target: 'dwd-order-user' },
          { id: 'e2', source: 'src-users', target: 'dwd-order-user' },
          { id: 'e3', source: 'src-payments', target: 'dwd-order-user' },
          { id: 'e4', source: 'dwd-order-user', target: 'ads-user-amount' },
        ],
      },
      node: {
        style: {
          fill: '#5B8FF9',
          labelText: (d: { id?: string; data?: { label?: string } }) => d.data?.label ?? d.id ?? '',
          labelFill: '#fff',
        },
      },
      edge: {
        style: {
          endArrow: true,
          stroke: '#99ADD1',
        },
      },
      layout: {
        type: 'dagre',
        rankdir: 'LR',
        nodesep: 30,
        ranksep: 60,
      },
    });

    graph.render();

    return () => {
      graph.destroy();
    };
  }, []);

  return (
    <Card title="数据血缘（示例图）">
      <Alert
        type="info"
        showIcon
        message="数据血缘页面为占位实现，下方为 G6 渲染的示例节点图，用于验证图表能力。"
        style={{ marginBottom: 16 }}
      />
      <div
        ref={containerRef}
        style={{ width: '100%', height: 520, border: '1px solid #f0f0f0', borderRadius: 6 }}
      />
    </Card>
  );
}
