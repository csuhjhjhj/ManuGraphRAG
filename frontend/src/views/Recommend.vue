<template>
  <div class="h-full flex flex-col gap-6 fade-in">
    <!-- 搜索区域 -->
    <div class="bg-white rounded-xl shadow-sm p-6">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-semibold text-gray-800">工艺推荐搜索</h3>
        <el-tag type="info" size="small">{{ kbName }}</el-tag>
      </div>
      <div class="flex gap-4">
        <el-input
          v-model="searchQuery"
          :placeholder="searchPlaceholder"
          size="large"
          class="flex-1"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <el-select v-model="searchType" size="large" style="width: 150px">
          <el-option label="全部类型" value="all" />
          <el-option label="工艺方法" value="process" />
          <el-option label="适用材料" value="material" />
          <el-option label="相关设备" value="equipment" />
          <el-option label="概念定义" value="definition" />
          <el-option label="结构组成" value="structure" />
        </el-select>
        
        <el-button type="primary" size="large" :loading="loading" @click="handleSearch">
          <el-icon class="mr-1"><Search /></el-icon>
          搜索推荐
        </el-button>
      </div>
      
      <!-- 快捷搜索标签 -->
      <div class="mt-4 flex flex-wrap gap-2">
        <span class="text-sm text-gray-500 mr-2">热门搜索：</span>
        <el-tag
          v-for="tag in hotTags"
          :key="tag"
          class="cursor-pointer"
          effect="plain"
          @click="quickSearch(tag)"
        >
          {{ tag }}
        </el-tag>
      </div>
    </div>
    
    <!-- 推荐结果 -->
    <div class="flex-1 bg-white rounded-xl shadow-sm p-6 overflow-hidden flex flex-col">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-semibold text-gray-800">
          推荐结果
          <span v-if="recommendations.length > 0" class="text-sm font-normal text-gray-500 ml-2">
            共 {{ recommendations.length }} 条
          </span>
        </h3>
        
        <el-radio-group v-model="viewMode" size="small">
          <el-radio-button value="card">
            <el-icon><Grid /></el-icon>
          </el-radio-button>
          <el-radio-button value="list">
            <el-icon><List /></el-icon>
          </el-radio-button>
        </el-radio-group>
      </div>
      
      <!-- 空状态 -->
      <div v-if="!loading && recommendations.length === 0" class="flex-1 flex items-center justify-center">
        <div class="text-center">
          <el-icon class="text-6xl text-gray-300 mb-4"><Search /></el-icon>
          <p class="text-gray-500">输入关键词搜索工艺推荐</p>
        </div>
      </div>
      
      <!-- 加载中 -->
      <div v-else-if="loading" class="flex-1 flex items-center justify-center">
        <el-icon class="text-4xl text-blue-500 animate-spin"><Loading /></el-icon>
      </div>
      
      <!-- 卡片视图 -->
      <div v-else-if="viewMode === 'card'" class="flex-1 overflow-y-auto">
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="(item, index) in recommendations"
            :key="index"
            class="p-4 border rounded-xl hover:shadow-md transition-shadow cursor-pointer"
            @click="showDetail(item)"
          >
            <div class="flex items-center space-x-2 mb-2">
              <el-tag size="small" :type="getTagType(item.predicate)">
                {{ item.predicate }}
              </el-tag>
            </div>
            <h4 class="font-medium text-gray-800 mb-2">{{ item.subject }}</h4>
            <p class="text-sm text-gray-500 line-clamp-3">{{ item.object }}</p>
          </div>
        </div>
      </div>
      
      <!-- 列表视图 -->
      <div v-else class="flex-1 overflow-y-auto">
        <el-table :data="recommendations" stripe>
          <el-table-column prop="subject" label="实体" min-width="150" />
          <el-table-column prop="predicate" label="关系" width="120">
            <template #default="{ row }">
              <el-tag size="small" :type="getTagType(row.predicate)">
                {{ row.predicate }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="object" label="内容" min-width="300" show-overflow-tooltip />
          <el-table-column label="操作" width="100" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link size="small" @click="showDetail(row)">
                详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="dialogVisible" title="知识详情" width="600px">
      <div v-if="currentItem" class="space-y-4">
        <div>
          <label class="text-sm text-gray-500">实体名称</label>
          <p class="text-lg font-medium text-gray-800">{{ currentItem.subject }}</p>
        </div>
        <div>
          <label class="text-sm text-gray-500">关系类型</label>
          <p>
            <el-tag :type="getTagType(currentItem.predicate)">
              {{ currentItem.predicate }}
            </el-tag>
          </p>
        </div>
        <div>
          <label class="text-sm text-gray-500">详细内容</label>
          <p class="text-gray-700 leading-relaxed">{{ currentItem.object }}</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="searchRelated">查看相关</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { useKnowledgeStore } from '@/stores/knowledge'

const knowledgeStore = useKnowledgeStore()
const kbName = computed(() => knowledgeStore.kbInfo.name)

const searchQuery = ref('')
const searchType = ref('all')
const loading = ref(false)
const recommendations = ref([])
const viewMode = ref('card')
const dialogVisible = ref(false)
const currentItem = ref(null)

// 根据知识库显示不同的搜索placeholder
const searchPlaceholder = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return '请输入要查询的核材料工艺、部件或材料，如：燃料元件、UO2芯块...'
  }
  return '请输入要查询的轨道交通工艺、部件或材料，如：转向架、铝合金车体...'
})

// 根据知识库显示不同的热门搜索
const hotTags = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return ['燃料元件', 'UO2芯块', '包壳管', '燃料棒', '格架', '焊接工艺']
  }
  return ['转向架', '车体', '焊接', '铝合金', '轮对', '制动装置']
})

const getTagType = (predicate) => {
  const types = {
    '定义': 'primary',
    '组成': 'success',
    '结构组成': 'success',
    '适用材料': 'warning',
    '材料': 'warning',
    '工艺方法': 'danger',
    '特点': 'info',
    '功能': ''
  }
  return types[predicate] || ''
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) {
    ElMessage.warning('请输入搜索内容')
    return
  }
  
  loading.value = true
  try {
    const res = await api.getRecommendations({
      query: searchQuery.value,
      type: searchType.value
    })
    
    if (res.code === 20000) {
      recommendations.value = res.data.recommendations || []
      if (recommendations.value.length === 0) {
        ElMessage.info('未找到相关推荐')
      }
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

const quickSearch = (tag) => {
  searchQuery.value = tag
  handleSearch()
}

const showDetail = (item) => {
  currentItem.value = item
  dialogVisible.value = true
}

const searchRelated = () => {
  if (currentItem.value) {
    searchQuery.value = currentItem.value.subject
    dialogVisible.value = false
    handleSearch()
  }
}
</script>

<style scoped>
.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
