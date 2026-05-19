import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)
  
  // 登录
  async function login(username, password) {
    try {
      const res = await api.login({ username, password })
      if (res.code === 20000) {
        token.value = res.data.token
        localStorage.setItem('token', res.data.token)
        return { success: true }
      }
      return { success: false, message: res.message }
    } catch (error) {
      return { success: false, message: error.message || '登录失败' }
    }
  }
  
  // 注册
  async function register(username, password, email) {
    try {
      const res = await api.register({ username, password, email })
      if (res.code === 20000) {
        return { success: true }
      }
      return { success: false, message: res.message }
    } catch (error) {
      return { success: false, message: error.message || '注册失败' }
    }
  }
  
  // 获取用户信息
  async function getUserInfo() {
    try {
      const res = await api.getUserInfo()
      if (res.code === 20000) {
        userInfo.value = res.data
        return res.data
      }
      return null
    } catch (error) {
      console.error('获取用户信息失败:', error)
      return null
    }
  }
  
  // 登出
  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }
  
  return {
    token,
    userInfo,
    login,
    register,
    getUserInfo,
    logout
  }
})
