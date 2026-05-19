<template>
  <div class="platform-page">
    <div class="platform-shell">
      <header class="platform-header">
        <div>
          <p class="platform-kicker">智能制造知识问答平台</p>
          <h1>选择业务平台</h1>
          <p class="platform-desc">进入对应领域后，问答、图谱、推荐与抽取功能会围绕当前平台知识库运行。</p>
        </div>
        <el-button class="ghost-button" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon>
          退出
        </el-button>
      </header>

      <section class="platform-grid">
        <article
          v-for="platform in platforms"
          :key="platform.type"
          class="platform-card"
          :class="[`platform-${platform.type}`, { active: currentKB === platform.type }]"
          @click="choosePlatform(platform.type)"
        >
          <div class="card-main">
            <div class="platform-icon">
              <el-icon><component :is="platform.icon" /></el-icon>
            </div>
            <div class="platform-copy">
              <div class="platform-card-top">
                <h2>{{ platform.title }}</h2>
                <span v-if="currentKB === platform.type" class="active-badge">当前</span>
              </div>
              <p>{{ platform.description }}</p>
            </div>
          </div>

          <div class="platform-tags">
            <span v-for="tag in platform.tags" :key="tag">{{ tag }}</span>
          </div>

          <el-button
            class="enter-button"
            :loading="loadingType === platform.type"
            @click.stop="choosePlatform(platform.type)"
          >
            进入平台
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </article>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useKnowledgeStore } from '@/stores/knowledge'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const knowledgeStore = useKnowledgeStore()
const userStore = useUserStore()
const loadingType = ref('')

const currentKB = computed(() => knowledgeStore.currentKB)

const platforms = [
  {
    type: 'rail',
    title: '轨道交通智能制造平台',
    description: '面向轨道车辆制造工艺、材料、设备与工艺参数的知识问答和推荐。',
    icon: 'Guide',
    tags: ['轨道车辆', '制造工艺', '工艺推荐']
  },
  {
    type: 'nuclear',
    title: '核材料智能制造平台',
    description: '面向核燃料元件、核材料加工与工艺知识的检索、抽取和图谱分析。',
    icon: 'Cpu',
    tags: ['核材料', '核燃料元件', '知识图谱']
  }
]

const choosePlatform = async (type) => {
  loadingType.value = type
  try {
    const result = await knowledgeStore.switchKB(type)
    if (result.success) {
      ElMessage.success(result.message || `已进入${knowledgeStore.getKBName()}`)
      router.push('/dashboard')
    } else {
      ElMessage.error(result.message || '切换平台失败')
    }
  } finally {
    loadingType.value = ''
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

onMounted(async () => {
  await knowledgeStore.loadKBList()
  await knowledgeStore.loadKBInfo()
})
</script>

<style scoped>
.platform-page {
  min-height: 100vh;
  padding: 56px 28px;
  background:
    linear-gradient(135deg, rgba(37, 99, 235, 0.12), transparent 28%),
    linear-gradient(225deg, rgba(20, 184, 166, 0.14), transparent 32%),
    #f6f8fb;
}

.platform-shell {
  max-width: 1120px;
  margin: 0 auto;
}

.platform-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 28px;
}

.platform-kicker {
  color: #2563eb;
  font-size: 14px;
  font-weight: 700;
}

.platform-header h1 {
  margin: 8px 0 10px;
  color: #0f172a;
  font-size: 38px;
  line-height: 1.16;
  font-weight: 800;
  letter-spacing: 0;
}

.platform-desc {
  max-width: 620px;
  color: #64748b;
  font-size: 16px;
  line-height: 1.7;
}

.ghost-button {
  flex: 0 0 auto;
  border-radius: 8px;
}

.platform-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px;
}

.platform-card {
  position: relative;
  display: flex;
  min-height: 310px;
  padding: 26px;
  overflow: hidden;
  cursor: pointer;
  flex-direction: column;
  justify-content: space-between;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0 18px 42px rgba(15, 23, 42, 0.08);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.platform-card::before {
  position: absolute;
  inset: 0 0 auto;
  height: 6px;
  content: '';
}

.platform-card:hover,
.platform-card.active {
  border-color: #93c5fd;
  box-shadow: 0 24px 56px rgba(15, 23, 42, 0.13);
  transform: translateY(-3px);
}

.platform-rail::before {
  background: linear-gradient(90deg, #2563eb, #0f766e);
}

.platform-nuclear::before {
  background: linear-gradient(90deg, #d97706, #16a34a);
}

.card-main {
  display: flex;
  align-items: flex-start;
  gap: 18px;
}

.platform-icon {
  display: grid;
  place-items: center;
  width: 58px;
  height: 58px;
  flex: 0 0 auto;
  color: #ffffff;
  border-radius: 8px;
  font-size: 28px;
}

.platform-rail .platform-icon {
  background: linear-gradient(135deg, #2563eb, #0f766e);
}

.platform-nuclear .platform-icon {
  background: linear-gradient(135deg, #d97706, #16a34a);
}

.platform-copy {
  min-width: 0;
}

.platform-card-top {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.platform-card h2 {
  margin: 0;
  color: #0f172a;
  font-size: 24px;
  line-height: 1.3;
  font-weight: 750;
  letter-spacing: 0;
}

.platform-card p {
  color: #64748b;
  font-size: 15px;
  line-height: 1.8;
}

.active-badge {
  flex: 0 0 auto;
  padding: 4px 8px;
  color: #0f766e;
  border-radius: 999px;
  background: #ccfbf1;
  font-size: 12px;
  font-weight: 700;
}

.platform-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 22px 0;
}

.platform-tags span {
  padding: 6px 10px;
  color: #475569;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  background: #f8fafc;
  font-size: 13px;
}

.enter-button {
  width: 100%;
  height: 44px;
  border-radius: 8px;
  font-weight: 700;
}

.platform-rail .enter-button {
  color: #ffffff;
  border: none;
  background: linear-gradient(135deg, #2563eb, #0f766e);
}

.platform-nuclear .enter-button {
  color: #ffffff;
  border: none;
  background: linear-gradient(135deg, #d97706, #16a34a);
}

@media (max-width: 860px) {
  .platform-page {
    padding: 32px 16px;
  }

  .platform-header {
    flex-direction: column;
  }

  .platform-header h1 {
    font-size: 30px;
  }

  .platform-grid {
    grid-template-columns: 1fr;
  }
}
</style>
