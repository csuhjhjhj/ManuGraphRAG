<template>
  <div class="h-full flex gap-6 fade-in">
    <!-- 输入区域 -->
    <div class="flex-1 bg-white rounded-xl shadow-sm flex flex-col">
      <div class="p-4 border-b">
        <div class="flex items-center justify-between">
          <h3 class="font-semibold text-gray-800">文本输入</h3>
          <el-tag type="info" size="small">保存到: {{ kbName }}</el-tag>
        </div>
        <p class="text-xs text-gray-500 mt-1">输入工艺相关文本，自动抽取实体和关系</p>
      </div>
      
      <div class="flex-1 p-4">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="12"
          :placeholder="inputPlaceholder"
          class="h-full"
        />
      </div>
      
      <div class="p-4 border-t flex justify-between items-center">
        <div class="text-sm text-gray-500">
          字数：{{ inputText.length }}
        </div>
        <div class="space-x-3">
          <el-button @click="clearInput">清空</el-button>
          <el-button @click="useSample">使用示例</el-button>
          <el-button type="primary" :loading="extracting" @click="extractEntities">
            <el-icon class="mr-1"><MagicStick /></el-icon>
            开始抽取
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 结果区域 -->
    <div class="w-96 flex flex-col gap-6">
      <!-- 实体抽取结果 -->
      <div class="bg-white rounded-xl shadow-sm flex-1 flex flex-col">
        <div class="p-4 border-b">
          <h3 class="font-semibold text-gray-800">实体抽取结果</h3>
        </div>
        
        <div class="flex-1 p-4 overflow-y-auto">
          <div v-if="!entities && !extracting" class="text-center py-8 text-gray-400">
            <el-icon class="text-4xl mb-2"><Document /></el-icon>
            <p>等待抽取...</p>
          </div>
          
          <div v-else-if="extracting" class="text-center py-8">
            <el-icon class="text-4xl text-blue-500 animate-spin"><Loading /></el-icon>
            <p class="text-gray-500 mt-2">正在抽取实体...</p>
          </div>
          
          <div v-else class="space-y-4">
            <div v-for="(items, type) in entities" :key="type">
              <h4 class="text-sm font-medium text-gray-600 mb-2">{{ type }}</h4>
              <div class="flex flex-wrap gap-2">
                <el-tag
                  v-for="item in items"
                  :key="item"
                  :type="getEntityTagType(type)"
                  effect="light"
                >
                  {{ item }}
                </el-tag>
                <span v-if="items.length === 0" class="text-xs text-gray-400">无</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 关系抽取结果 -->
      <div class="bg-white rounded-xl shadow-sm flex-1 flex flex-col">
        <div class="p-4 border-b flex items-center justify-between">
          <h3 class="font-semibold text-gray-800">关系抽取结果</h3>
          <div class="space-x-2">
            <el-button 
              type="primary" 
              size="small" 
              :loading="extractingRelations"
              :disabled="!inputText.trim()"
              @click="extractRelations"
            >
              抽取关系
            </el-button>
            <el-button 
              type="success" 
              size="small" 
              :loading="saving"
              :disabled="!relations || relations.length === 0"
              @click="saveToKnowledge"
            >
              <el-icon class="mr-1"><FolderAdd /></el-icon>
              保存
            </el-button>
          </div>
        </div>
        
        <div class="flex-1 p-4 overflow-y-auto">
          <div v-if="!relations && !extractingRelations" class="text-center py-8 text-gray-400">
            <el-icon class="text-4xl mb-2"><Connection /></el-icon>
            <p>点击"抽取关系"按钮</p>
          </div>
          
          <div v-else-if="extractingRelations" class="text-center py-8">
            <el-icon class="text-4xl text-blue-500 animate-spin"><Loading /></el-icon>
            <p class="text-gray-500 mt-2">正在抽取关系...</p>
          </div>
          
          <div v-else class="space-y-3">
            <div
              v-for="(triple, index) in relations"
              :key="index"
              class="p-3 bg-gray-50 rounded-lg"
            >
              <div class="flex items-center space-x-2 text-sm">
                <span class="font-medium text-blue-600">{{ triple.subject }}</span>
                <el-icon class="text-gray-400"><Right /></el-icon>
                <el-tag size="small" type="warning">{{ triple.predicate }}</el-tag>
                <el-icon class="text-gray-400"><Right /></el-icon>
                <span class="text-gray-600">{{ triple.object }}</span>
              </div>
            </div>
            
            <div v-if="relations.length === 0" class="text-center py-4 text-gray-400">
              未抽取到关系
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { useKnowledgeStore } from '@/stores/knowledge'

const knowledgeStore = useKnowledgeStore()
const kbName = computed(() => knowledgeStore.kbInfo.name)

const inputText = ref('')
const extracting = ref(false)
const extractingRelations = ref(false)
const saving = ref(false)
const entities = ref(null)
const relations = ref(null)

// 根据知识库显示不同的placeholder
const inputPlaceholder = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return '请输入要抽取的文本内容，例如：\n\n燃料元件是核反应堆的核心部件，由燃料棒、格架、上下管座等组成。燃料棒内装有UO2陶瓷芯块，外包锆合金包壳管。'
  }
  return '请输入要抽取的文本内容，例如：\n\n转向架是介于车体与轨道之间的走行装置，它承受来自车体的全部载荷，并将载荷传递给轮对，再经轮轨接触传至钢轨。转向架由构架、轮对、轴箱、弹簧减振装置、制动装置等组成。'
})

// 根据知识库显示不同的示例文本
const sampleText = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return `燃料元件是核反应堆的核心部件，由燃料棒、格架、上下管座等组成。燃料棒内装有UO2陶瓷芯块，外包锆合金包壳管。

UO2芯块是核燃料的主要形式，通过粉末冶金工艺制造。制造过程包括粉末制备、压制成型、烧结致密化等工序。芯块密度应达到理论密度的95%以上。

包壳管采用锆-4合金材料，具有良好的抗腐蚀性能和低中子吸收截面。焊接工艺采用TIG焊或电子束焊，确保燃料棒的密封性。`
  }
  return `转向架是介于车体与轨道之间的走行装置，它承受来自车体的全部载荷，并将载荷传递给轮对，再经轮轨接触传至钢轨。转向架由构架、轮对、轴箱、弹簧减振装置、制动装置等组成。

车体是容纳乘客和驾驶员的地方，也是安装与连接车辆其他组成部分的基础。车体的主要结构包括底架、端墙、侧墙和车顶。高速动车组车体通常采用铝合金材料制造，以实现轻量化设计。

焊接是轨道车辆制造中最重要的连接工艺之一。铝合金车体主要采用MIG焊和FSW搅拌摩擦焊工艺进行连接。焊接质量直接影响车辆的安全性和使用寿命。`
})

const getEntityTagType = (type) => {
  const types = {
    '工艺名称': 'danger',
    '设备名称': 'primary',
    '材料名称': 'warning',
    '参数指标': 'success'
  }
  return types[type] || ''
}

const clearInput = () => {
  inputText.value = ''
  entities.value = null
  relations.value = null
}

const useSample = () => {
  inputText.value = sampleText
}

const extractEntities = async () => {
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入文本内容')
    return
  }
  
  extracting.value = true
  entities.value = null
  
  try {
    const res = await api.extractEntities({ text: inputText.value })
    
    if (res.code === 20000) {
      entities.value = res.data.entities
      ElMessage.success('实体抽取完成')
    } else {
      ElMessage.error(res.message || '抽取失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    extracting.value = false
  }
}

const extractRelations = async () => {
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入文本内容')
    return
  }
  
  extractingRelations.value = true
  relations.value = null
  
  try {
    const res = await api.extractRelations({ text: inputText.value })
    
    if (res.code === 20000) {
      relations.value = res.data.triples || []
      ElMessage.success('关系抽取完成')
    } else {
      ElMessage.error(res.message || '抽取失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    extractingRelations.value = false
  }
}

const saveToKnowledge = async () => {
  if (!relations.value || relations.value.length === 0) {
    ElMessage.warning('没有可保存的关系')
    return
  }
  
  saving.value = true
  try {
    const res = await api.saveExtractedKnowledge({
      triples: relations.value
    })
    
    if (res.code === 20000) {
      ElMessage.success(res.message || '保存成功')
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    saving.value = false
  }
}
</script>
