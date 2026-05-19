import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const request = axios.create({
  baseURL: '/api',
  timeout: 60000
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      const { status, data } = error.response
      if (status === 401) {
        localStorage.removeItem('token')
        window.location.href = '/login'
      } else {
        ElMessage.error(data.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请稍后重试')
    }
    return Promise.reject(error)
  }
)

// API接口
const api = {
  // 用户相关
  login: (data) => request.post('/login', data),
  register: (data) => request.post('/register', data),
  getUserInfo: () => request.get('/user/info'),
  logout: () => request.post('/user/logout'),
  
  // 问答相关
  chat: (data) => request.post('/chat', data),
  
  // 推荐相关
  getRecommendations: (data) => request.post('/recommend', data),
  getRelatedProcesses: (entity) => request.get('/recommend/related', { params: { entity } }),
  
  // 知识图谱相关
  getKnowledgeGraph: (data) => request.post('/kg/graph', data),
  searchKnowledgeGraph: (keyword) => request.get('/kg/search', { params: { keyword } }),
  getKGStatistics: () => request.get('/kg/statistics'),
  getKGTree: () => request.get('/kg/tree'),
  
  // 实体抽取相关
  extractEntities: (data) => request.post('/extract', data),
  extractRelations: (data) => request.post('/extract/relations', data),
  saveExtractedKnowledge: (data) => request.post('/extract/save', data),
  
  // 首页数据
  getDashboardStats: () => request.get('/dashboard/stats'),
  
  // 知识库切换
  getKBList: () => request.get('/kb/list'),
  switchKB: (data) => request.post('/kb/switch', data),
  getKBInfo: () => request.get('/kb/info')
}

export default api
