<template>
  <div class="flex h-screen bg-gray-50">
    <!-- 侧边栏 -->
    <aside class="w-64 bg-white shadow-lg flex flex-col">
      <!-- Logo + 知识库切换 -->
      <div class="kb-header">
        <div class="brand-row">
          <div class="brand-mark">
            <el-icon><Connection /></el-icon>
          </div>
          <div class="brand-copy">
            <h1 class="brand-title">智能制造知识平台</h1>
            <p class="brand-subtitle">Knowledge Base</p>
          </div>
        </div>

        <div class="kb-switch-card">
          <div class="kb-card-top">
            <span class="kb-label">
              <span class="kb-status-dot"></span>
              当前知识库
            </span>
            <span class="kb-type">{{ currentKB?.toUpperCase() }}</span>
          </div>

          <el-select
            v-model="currentKB"
            class="kb-selector"
            popper-class="kb-selector-popper"
            placement="right-start"
            :teleported="true"
            fit-input-width
            @change="switchKnowledgeBase"
          >
            <template #prefix>
              <el-icon><Collection /></el-icon>
            </template>
            <el-option
              v-for="kb in knowledgeBases"
              :key="kb.type"
              :label="kb.name"
              :value="kb.type"
            >
              <div class="kb-option">
                <span class="kb-option-icon">{{ kb.type === 'nuclear' ? 'N' : 'R' }}</span>
                <span class="kb-option-name">{{ kb.name }}</span>
              </div>
            </el-option>
          </el-select>
          <button class="platform-switch-link" type="button" @click="router.push('/platform-select')">
            <el-icon><Switch /></el-icon>
            切换平台入口
          </button>
        </div>
      </div>
      
      <!-- 菜单 -->
      <el-menu
        :default-active="activeMenu"
        class="flex-1 border-none"
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>工艺问答</span>
        </el-menu-item>
        <el-menu-item index="/recommend">
          <el-icon><Promotion /></el-icon>
          <span>工艺推荐</span>
        </el-menu-item>
        <el-menu-item index="/knowledge-graph">
          <el-icon><Share /></el-icon>
          <span>知识图谱</span>
        </el-menu-item>
        <el-menu-item index="/entity-extract">
          <el-icon><Document /></el-icon>
          <span>实体抽取</span>
        </el-menu-item>
      </el-menu>
      
      <!-- 用户信息 -->
      <div class="p-4 border-t">
        <div class="flex items-center space-x-3">
          <el-avatar :size="40" :src="userInfo?.avatar || defaultAvatar">
            {{ userInfo?.name?.charAt(0) || 'U' }}
          </el-avatar>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-gray-900 truncate">
              {{ userInfo?.name || '用户' }}
            </p>
            <p class="text-xs text-gray-500 truncate">
              {{ userInfo?.roles?.join(', ') || '普通用户' }}
            </p>
          </div>
          <el-dropdown @command="handleCommand">
            <el-icon class="cursor-pointer text-gray-400 hover:text-gray-600">
              <Setting />
            </el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </aside>
    
    <!-- 主内容区 -->
    <main class="flex-1 flex flex-col overflow-hidden">
      <!-- 顶部导航 -->
      <header class="h-16 bg-white shadow-sm flex items-center justify-between px-6">
        <div class="flex items-center space-x-4">
          <h2 class="text-xl font-semibold text-gray-800">{{ currentTitle }}</h2>
        </div>
        <div class="flex items-center space-x-4">
          <el-badge :value="0" :hidden="true">
            <el-button circle>
              <el-icon><Bell /></el-icon>
            </el-button>
          </el-badge>
        </div>
      </header>
      
      <!-- 内容区 -->
      <div class="flex-1 overflow-auto p-6">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useKnowledgeStore } from '@/stores/knowledge'
import { ElMessageBox, ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const knowledgeStore = useKnowledgeStore()

const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'

const userInfo = ref(null)

// 知识库相关 - 使用store
const currentKB = computed(() => knowledgeStore.currentKB)
const knowledgeBases = computed(() => knowledgeStore.knowledgeBases)

const switchKnowledgeBase = async (kbType) => {
  const result = await knowledgeStore.switchKB(kbType)
  if (result.success) {
    ElMessage.success(result.message || `已切换到: ${knowledgeStore.getKBName()}`)
    router.go(0)
  } else {
    ElMessage.error(result.message)
  }
}

const activeMenu = computed(() => route.path)

const currentTitle = computed(() => {
  const titles = {
    '/dashboard': '首页',
    '/chat': '工艺问答',
    '/recommend': '工艺推荐',
    '/knowledge-graph': '知识图谱',
    '/entity-extract': '实体抽取',
    '/profile': '个人中心'
  }
  return titles[route.path] || '工艺推荐系统'
})

const handleCommand = (command) => {
  if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      userStore.logout()
      router.push('/login')
    }).catch(() => {})
  } else if (command === 'profile') {
    router.push('/profile')
  }
}

onMounted(async () => {
  userInfo.value = await userStore.getUserInfo()
  await knowledgeStore.loadKBList()
  await knowledgeStore.loadKBInfo()
})
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

:deep(.el-menu-item) {
  height: 50px;
  line-height: 50px;
  margin: 4px 8px;
  border-radius: 8px;
}

:deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
}

:deep(.el-menu-item:hover:not(.is-active)) {
  background-color: #f3f4f6;
}

.kb-header {
  padding: 18px 14px 16px;
  border-bottom: 1px solid rgba(219, 234, 254, 0.9);
  background:
    radial-gradient(circle at top left, rgba(56, 189, 248, 0.26), transparent 34%),
    linear-gradient(145deg, #0f4fd7 0%, #1e67d8 46%, #0f766e 100%);
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  margin-bottom: 14px;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  flex: 0 0 auto;
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.38);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.16);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22);
}

.brand-copy {
  min-width: 0;
}

.brand-title {
  margin: 0;
  color: #ffffff;
  font-size: 15px;
  line-height: 1.25;
  font-weight: 700;
  letter-spacing: 0;
}

.brand-subtitle {
  margin-top: 2px;
  color: rgba(224, 242, 254, 0.78);
  font-size: 11px;
  line-height: 1.2;
}

.kb-switch-card {
  padding: 10px;
  border: 1px solid rgba(255, 255, 255, 0.36);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.14);
  box-shadow: 0 12px 24px rgba(15, 23, 42, 0.16);
  backdrop-filter: blur(12px);
}

.platform-switch-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  width: 100%;
  height: 30px;
  margin-top: 8px;
  color: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.26);
  border-radius: 8px;
  background: rgba(15, 23, 42, 0.12);
  font-size: 12px;
  font-weight: 650;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.platform-switch-link:hover {
  border-color: rgba(255, 255, 255, 0.52);
  background: rgba(255, 255, 255, 0.16);
}

.kb-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.kb-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: rgba(255, 255, 255, 0.88);
  font-size: 12px;
  line-height: 1;
  font-weight: 600;
}

.kb-status-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #5eead4;
  box-shadow: 0 0 0 3px rgba(94, 234, 212, 0.18);
}

.kb-type {
  max-width: 58px;
  overflow: hidden;
  color: rgba(255, 255, 255, 0.7);
  font-size: 10px;
  line-height: 1;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.kb-selector {
  width: 100%;
}

:deep(.kb-selector .el-input__wrapper) {
  min-height: 36px;
  padding: 0 10px;
  border: 1px solid rgba(255, 255, 255, 0.42);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 8px 18px rgba(15, 23, 42, 0.14);
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

:deep(.kb-selector .el-input__wrapper:hover),
:deep(.kb-selector .el-input__wrapper.is-focus) {
  border-color: #99f6e4;
  box-shadow: 0 10px 22px rgba(15, 118, 110, 0.18);
  transform: translateY(-1px);
}

:deep(.kb-selector .el-input__prefix) {
  color: #0f766e;
}

:deep(.kb-selector .el-input__inner) {
  color: #0f172a;
  font-size: 13px;
  font-weight: 650;
}

:deep(.kb-selector .el-select__caret) {
  color: #2563eb;
}

:global(.kb-selector-popper.el-select__popper) {
  border: 1px solid #dbeafe;
  border-radius: 8px;
  box-shadow: 0 18px 36px rgba(15, 23, 42, 0.16);
}

:global(.kb-selector-popper .el-select-dropdown__item) {
  height: 42px;
  padding: 0 10px;
}

:global(.kb-selector-popper .el-select-dropdown__item.is-selected) {
  color: #0f766e;
  background: #ecfeff;
}

.kb-option {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.kb-option-icon {
  display: inline-grid;
  place-items: center;
  width: 24px;
  height: 24px;
  flex: 0 0 auto;
  color: #ffffff;
  border-radius: 7px;
  background: linear-gradient(135deg, #2563eb 0%, #0f766e 100%);
  font-size: 11px;
  font-weight: 700;
}

.kb-option-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
