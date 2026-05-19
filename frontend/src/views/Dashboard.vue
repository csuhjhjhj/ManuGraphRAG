<template>
  <div class="space-y-6 fade-in">
    <!-- 欢迎横幅 -->
    <div class="bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl p-8 text-white">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold mb-2">{{ platformTitle }}</h1>
          <p class="text-blue-100 text-lg">
            当前知识库: <span class="font-semibold">{{ kbInfo.name }}</span>
            <span class="ml-4 text-sm">{{ kbInfo.description }}</span>
          </p>
        </div>
        <div class="hidden lg:block">
          <el-icon class="text-8xl text-white/20"><Setting /></el-icon>
        </div>
      </div>
    </div>
    
    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <div class="bg-white rounded-xl shadow-sm p-6 card-hover">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-500 text-sm">知识实体</p>
            <p class="text-3xl font-bold text-gray-800 mt-2">{{ stats.totalEntities }}</p>
          </div>
          <div class="w-14 h-14 bg-blue-100 rounded-xl flex items-center justify-center">
            <el-icon class="text-2xl text-blue-500"><Collection /></el-icon>
          </div>
        </div>
      </div>
      
      <div class="bg-white rounded-xl shadow-sm p-6 card-hover">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-500 text-sm">知识关系</p>
            <p class="text-3xl font-bold text-gray-800 mt-2">{{ stats.totalRelations }}</p>
          </div>
          <div class="w-14 h-14 bg-green-100 rounded-xl flex items-center justify-center">
            <el-icon class="text-2xl text-green-500"><Connection /></el-icon>
          </div>
        </div>
      </div>
      
      <div class="bg-white rounded-xl shadow-sm p-6 card-hover">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-500 text-sm">关系类型</p>
            <p class="text-3xl font-bold text-gray-800 mt-2">{{ stats.totalCategories }}</p>
          </div>
          <div class="w-14 h-14 bg-purple-100 rounded-xl flex items-center justify-center">
            <el-icon class="text-2xl text-purple-500"><Menu /></el-icon>
          </div>
        </div>
      </div>
      
      <div class="bg-white rounded-xl shadow-sm p-6 card-hover">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-500 text-sm">系统功能</p>
            <p class="text-3xl font-bold text-gray-800 mt-2">5</p>
          </div>
          <div class="w-14 h-14 bg-orange-100 rounded-xl flex items-center justify-center">
            <el-icon class="text-2xl text-orange-500"><Cpu /></el-icon>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 功能入口 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 快捷功能 -->
      <div class="bg-white rounded-xl shadow-sm p-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-4">快捷功能</h3>
        <div class="grid grid-cols-2 gap-4">
          <router-link to="/chat" class="block">
            <div class="p-4 bg-blue-50 rounded-xl hover:bg-blue-100 transition-colors cursor-pointer">
              <el-icon class="text-3xl text-blue-500 mb-2"><ChatDotRound /></el-icon>
              <h4 class="font-medium text-gray-800">工艺问答</h4>
              <p class="text-sm text-gray-500 mt-1">智能问答系统</p>
            </div>
          </router-link>
          
          <router-link to="/recommend" class="block">
            <div class="p-4 bg-green-50 rounded-xl hover:bg-green-100 transition-colors cursor-pointer">
              <el-icon class="text-3xl text-green-500 mb-2"><Promotion /></el-icon>
              <h4 class="font-medium text-gray-800">工艺推荐</h4>
              <p class="text-sm text-gray-500 mt-1">智能推荐引擎</p>
            </div>
          </router-link>
          
          <router-link to="/knowledge-graph" class="block">
            <div class="p-4 bg-purple-50 rounded-xl hover:bg-purple-100 transition-colors cursor-pointer">
              <el-icon class="text-3xl text-purple-500 mb-2"><Share /></el-icon>
              <h4 class="font-medium text-gray-800">知识图谱</h4>
              <p class="text-sm text-gray-500 mt-1">可视化展示</p>
            </div>
          </router-link>
          
          <router-link to="/entity-extract" class="block">
            <div class="p-4 bg-orange-50 rounded-xl hover:bg-orange-100 transition-colors cursor-pointer">
              <el-icon class="text-3xl text-orange-500 mb-2"><Document /></el-icon>
              <h4 class="font-medium text-gray-800">实体抽取</h4>
              <p class="text-sm text-gray-500 mt-1">知识抽取工具</p>
            </div>
          </router-link>
        </div>
      </div>
      
      <!-- 关系类型统计 -->
      <div class="bg-white rounded-xl shadow-sm p-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-4">关系类型分布</h3>
        <div ref="chartRef" class="h-64"></div>
      </div>
    </div>
    
    <!-- 系统说明 -->
    <div class="bg-white rounded-xl shadow-sm p-6">
      <h3 class="text-lg font-semibold text-gray-800 mb-4">系统说明</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="flex items-start space-x-3">
          <div class="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <el-icon class="text-blue-500"><ChatDotRound /></el-icon>
          </div>
          <div>
            <h4 class="font-medium text-gray-800">工艺问答</h4>
            <p class="text-sm text-gray-500 mt-1">基于大模型的智能问答，回答轨道车辆制造工艺相关问题</p>
          </div>
        </div>
        
        <div class="flex items-start space-x-3">
          <div class="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <el-icon class="text-green-500"><Promotion /></el-icon>
          </div>
          <div>
            <h4 class="font-medium text-gray-800">工艺推荐</h4>
            <p class="text-sm text-gray-500 mt-1">根据需求推荐相关工艺方法、材料和设备</p>
          </div>
        </div>
        
        <div class="flex items-start space-x-3">
          <div class="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <el-icon class="text-purple-500"><Share /></el-icon>
          </div>
          <div>
            <h4 class="font-medium text-gray-800">知识图谱</h4>
            <p class="text-sm text-gray-500 mt-1">可视化展示工艺知识结构和关联关系</p>
          </div>
        </div>
        
        <div class="flex items-start space-x-3">
          <div class="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <el-icon class="text-orange-500"><Document /></el-icon>
          </div>
          <div>
            <h4 class="font-medium text-gray-800">实体抽取</h4>
            <p class="text-sm text-gray-500 mt-1">从文本中自动抽取工艺实体和关系</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import api from '@/api'
import { useKnowledgeStore } from '@/stores/knowledge'

const knowledgeStore = useKnowledgeStore()
const kbInfo = computed(() => knowledgeStore.kbInfo)
const platformTitle = computed(() => (
  knowledgeStore.currentKB === 'nuclear'
    ? '核材料智能制造知识平台'
    : '轨道交通智能制造知识平台'
))

const stats = ref({
  totalEntities: 0,
  totalRelations: 0,
  totalCategories: 0
})

const chartRef = ref(null)
let chartInstance = null

const fetchStats = async () => {
  try {
    const res = await api.getDashboardStats()
    if (res.code === 20000) {
      stats.value = res.data
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const fetchPredicates = async () => {
  try {
    const res = await api.getKGStatistics()
    if (res.code === 20000 && res.data.predicates) {
      initChart(res.data.predicates)
    }
  } catch (error) {
    console.error('获取关系类型失败:', error)
  }
}

const initChart = (predicates) => {
  if (!chartRef.value) return
  
  chartInstance = echarts.init(chartRef.value)
  
  const data = predicates.slice(0, 10).map(p => ({
    name: p.name,
    value: p.count
  }))
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      type: 'scroll',
      orient: 'vertical',
      right: 10,
      top: 20,
      bottom: 20
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: data
      }
    ],
    color: ['#3b82f6', '#10b981', '#8b5cf6', '#f59e0b', '#ef4444', '#06b6d4', '#ec4899', '#84cc16', '#6366f1', '#f97316']
  }
  
  chartInstance.setOption(option)
}

const handleResize = () => {
  chartInstance?.resize()
}

onMounted(() => {
  fetchStats()
  fetchPredicates()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})
</script>
