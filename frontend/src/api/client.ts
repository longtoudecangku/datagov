import axios from 'axios';

// 统一后端入口：开发环境经 vite proxy 转发到 http://localhost:8000
const client = axios.create({
  baseURL: '/api/v1',
  timeout: 10000,
});

// 请求失败时静默降级，由各调用方 catch 处理，避免白屏
client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (import.meta.env.DEV) {
      console.warn('[DataGov] API 请求失败：', error?.message ?? error);
    }
    return Promise.reject(error);
  }
);

export default client;
