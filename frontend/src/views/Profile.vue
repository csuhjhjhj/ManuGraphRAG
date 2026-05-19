<template>
  <div class="max-w-4xl mx-auto space-y-6 fade-in">
    <!-- 个人信息卡片 -->
    <div class="bg-white rounded-xl shadow-sm overflow-hidden">
      <!-- 封面 -->
      <div class="h-32 bg-gradient-to-r from-blue-500 to-purple-600"></div>
      
      <!-- 头像和基本信息 -->
      <div class="px-6 pb-6">
        <div class="flex items-end -mt-12 mb-4">
          <el-avatar :size="100" class="border-4 border-white shadow-lg">
            {{ userInfo?.name?.charAt(0) || 'U' }}
          </el-avatar>
          <div class="ml-4 mb-2">
            <h2 class="text-2xl font-bold text-gray-800">{{ userInfo?.name || '用户' }}</h2>
            <p class="text-gray-500">{{ userInfo?.introduction || '暂无简介' }}</p>
          </div>
        </div>
        
        <div class="flex space-x-6 text-sm">
          <div class="flex items-center text-gray-500">
            <el-icon class="mr-1"><User /></el-icon>
            <span>角色: {{ userInfo?.roles?.join(', ') || '普通用户' }}</span>
          </div>
          <div class="flex items-center text-gray-500">
            <el-icon class="mr-1"><Calendar /></el-icon>
            <span>加入时间: {{ formatDate(userInfo?.created_at) }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 修改信息 -->
    <div class="bg-white rounded-xl shadow-sm p-6">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">修改个人信息</h3>
      
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>
        
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        
        <el-form-item label="个人简介" prop="introduction">
          <el-input
            v-model="form.introduction"
            type="textarea"
            :rows="3"
            placeholder="介绍一下自己"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="saveProfile">
            保存修改
          </el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <!-- 修改密码 -->
    <div class="bg-white rounded-xl shadow-sm p-6">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">修改密码</h3>
      
      <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="100px">
        <el-form-item label="当前密码" prop="oldPassword">
          <el-input
            v-model="passwordForm.oldPassword"
            type="password"
            placeholder="请输入当前密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            placeholder="请输入新密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            placeholder="请再次输入新密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" :loading="changingPassword" @click="changePassword">
            修改密码
          </el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <!-- 账号操作 -->
    <div class="bg-white rounded-xl shadow-sm p-6">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">账号操作</h3>
      
      <div class="flex items-center justify-between p-4 bg-red-50 rounded-lg">
        <div>
          <h4 class="font-medium text-red-800">退出登录</h4>
          <p class="text-sm text-red-600">退出当前账号</p>
        </div>
        <el-button type="danger" @click="handleLogout">
          退出登录
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const userInfo = ref(null)
const saving = ref(false)
const changingPassword = ref(false)

const formRef = ref(null)
const passwordFormRef = ref(null)

const form = ref({
  username: '',
  email: '',
  introduction: ''
})

const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const rules = {
  email: [
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.value.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const loadUserInfo = async () => {
  userInfo.value = await userStore.getUserInfo()
  if (userInfo.value) {
    form.value.username = userInfo.value.name || ''
    form.value.email = userInfo.value.email || ''
    form.value.introduction = userInfo.value.introduction || ''
  }
}

const saveProfile = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      saving.value = true
      try {
        // 这里应该调用更新接口
        ElMessage.success('保存成功')
      } finally {
        saving.value = false
      }
    }
  })
}

const changePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changingPassword.value = true
      try {
        // 这里应该调用修改密码接口
        ElMessage.success('密码修改成功，请重新登录')
        userStore.logout()
        router.push('/login')
      } finally {
        changingPassword.value = false
      }
    }
  })
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    userStore.logout()
    router.push('/login')
  }).catch(() => {})
}

onMounted(() => {
  loadUserInfo()
})
</script>
