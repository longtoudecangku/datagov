import { Layout, Menu, Typography } from 'antd';
import type { MenuProps } from 'antd';
import {
  DatabaseOutlined,
  CheckCircleOutlined,
  ApartmentOutlined,
  GoldOutlined,
} from '@ant-design/icons';
import { Routes, Route, Navigate, useLocation, useNavigate } from 'react-router-dom';
import CatalogPage from './pages/CatalogPage';
import QualityPage from './pages/QualityPage';
import LineagePage from './pages/LineagePage';
import AssetsPage from './pages/AssetsPage';

const { Sider, Header, Content } = Layout;

const menuItems: MenuProps['items'] = [
  { key: '/catalog', icon: <DatabaseOutlined />, label: '数据目录' },
  { key: '/quality', icon: <CheckCircleOutlined />, label: '数据质量' },
  { key: '/lineage', icon: <ApartmentOutlined />, label: '数据血缘' },
  { key: '/assets', icon: <GoldOutlined />, label: '数据资产' },
];

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={220}>
        <div className="app-logo">DataGov</div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header
          style={{
            background: '#fff',
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            borderBottom: '1px solid #f0f0f0',
          }}
        >
          <Typography.Title level={4} style={{ margin: 0 }}>
            数据治理平台
          </Typography.Title>
        </Header>
        <Content style={{ margin: 24 }}>
          <Routes>
            <Route path="/" element={<Navigate to="/catalog" replace />} />
            <Route path="/catalog" element={<CatalogPage />} />
            <Route path="/quality" element={<QualityPage />} />
            <Route path="/lineage" element={<LineagePage />} />
            <Route path="/assets" element={<AssetsPage />} />
            <Route path="*" element={<Navigate to="/catalog" replace />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
}
