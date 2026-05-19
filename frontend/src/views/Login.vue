<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-500 via-blue-600 to-purple-700">
    <!-- 背景装饰 -->
    <div class="absolute inset-0 overflow-hidden">
      <div class="absolute -top-40 -right-40 w-80 h-80 bg-white/10 rounded-full blur-3xl"></div>
      <div class="absolute -bottom-40 -left-40 w-80 h-80 bg-white/10 rounded-full blur-3xl"></div>
    </div>
    
    <div class="relative z-10 w-full max-w-md px-6">
      <!-- 登录卡片 -->
      <div class="bg-white rounded-2xl shadow-2xl p-8">
        <!-- Logo和标题 -->
        <div class="text-center mb-8">
          <div class="inline-flex items-center justify-center w-16 h-16 bg-blue-500 rounded-2xl mb-4">
            <el-icon class="text-3xl text-white"><Setting /></el-icon>
          </div>
          <h1 class="text-xl font-bold text-gray-800">轨道交通与核材料智能制造知识问答平台</h1>
          <p class="text-gray-500 mt-2">北航智能制造研究团队</p>
        </div>
        
        <!-- 登录表单 -->
        <el-form ref="formRef" :model="form" :rules="rules" @submit.prevent="handleLogin">
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="w-full"
              :loading="loading"
              @click="handleLogin"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>
        
        <!-- 其他选项 -->
        <div class="flex items-center justify-between text-sm">
          <el-checkbox v-model="rememberMe">记住我</el-checkbox>
          <router-link to="/register" class="text-blue-500 hover:text-blue-600">
            注册账号
          </router-link>
        </div>
        
        <!-- 测试账号提示 -->
        <div class="mt-6 p-4 bg-blue-50 rounded-lg">
          <p class="text-xs text-blue-600 text-center">
            测试账号: admin / admin123 或 user / user123
          </p>
        </div>
      </div>
      
      <!-- 版权信息 -->
      <p class="text-center text-white/60 text-sm mt-6">
        © 2026 北航智能制造团队
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, shallowRef } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const rememberMe = ref(false)

const form = ref({
  username: '',
  password: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const result = await userStore.login(form.value.username, form.value.password)
        if (result.success) {
          ElMessage.success('登录成功')
          router.push('/platform-select')
        } else {
          ElMessage.error(result.message || '登录失败')
        }
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
:deep(.el-input__wrapper) {
  border-radius: 10px;
  padding: 4px 12px;
}

:deep(.el-button--primary) {
  border-radius: 10px;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border: none;
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
}
</style>
