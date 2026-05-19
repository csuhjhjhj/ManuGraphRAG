<template>
  <div class="h-full flex gap-6 fade-in">
    <!-- 左侧控制面板 -->
    <div class="w-80 bg-white rounded-xl shadow-sm flex flex-col">
      <!-- 搜索 -->
      <div class="p-4 border-b">
        <h3 class="font-semibold text-gray-800 mb-1">知识图谱浏览</h3>
        <p class="text-xs text-gray-500 mb-3">当前: {{ kbName }}</p>
        <el-input
          v-model="searchKeyword"
          placeholder="搜索节点..."
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <!-- 搜索结果 -->
        <div v-if="searchResults.length > 0" class="mt-3 max-h-40 overflow-y-auto">
          <div
            v-for="node in searchResults"
            :key="node.name"
            class="p-2 hover:bg-gray-100 rounded cursor-pointer text-sm"
            @click="selectNode(node.name)"
          >
            <span class="font-medium">{{ node.name }}</span>
            <span class="text-gray-400 ml-2">({{ node.count }})</span>
          </div>
        </div>
      </div>
      
      <!-- 图谱控制 -->
      <div class="p-4 border-b">
        <h4 class="text-sm font-medium text-gray-600 mb-3">显示设置</h4>
        
        <div class="space-y-3">
          <div>
            <label class="text-xs text-gray-500">中心节点</label>
            <el-input
              v-model="centerNode"
              placeholder="输入中心节点名称"
              size="small"
            />
          </div>
          
          <div>
            <label class="text-xs text-gray-500">扩展层级</label>
            <el-select v-model="hopLevel" size="small" class="w-full">
              <el-option label="一阶邻居" :value="1" />
              <el-option label="二阶邻居" :value="2" />
              <el-option label="三阶邻居" :value="3" />
            </el-select>
          </div>
          
          <div>
            <label class="text-xs text-gray-500">全局图节点数量 (共 {{ maxNodeLimit }} 个)</label>
            <el-slider 
              v-model="nodeLimit" 
              :min="100" 
              :max="maxNodeLimit" 
              :step="100"
              :show-tooltip="true"
              :format-tooltip="(val) => val + ' 节点'"
              size="small"
            />
          </div>
          
          <el-button type="primary" size="small" class="w-full" @click="loadSubgraph">
            加载子图
          </el-button>
          
          <el-button size="small" class="w-full" @click="loadGlobalGraph">
            加载全局图 ({{ nodeLimit }}节点)
          </el-button>
        </div>
      </div>
      
      <!-- 统计信息 -->
      <div class="p-4 border-b">
        <h4 class="text-sm font-medium text-gray-600 mb-3">图谱统计</h4>
        <div class="grid grid-cols-2 gap-3">
          <div class="text-center p-3 bg-blue-50 rounded-lg">
            <p class="text-2xl font-bold text-blue-600">{{ graphStats.nodes }}</p>
            <p class="text-xs text-gray-500">节点数</p>
          </div>
          <div class="text-center p-3 bg-green-50 rounded-lg">
            <p class="text-2xl font-bold text-green-600">{{ graphStats.links }}</p>
            <p class="text-xs text-gray-500">关系数</p>
          </div>
        </div>
      </div>
      
      <!-- 图例 -->
      <div class="p-4 flex-1 overflow-y-auto">
        <h4 class="text-sm font-medium text-gray-600 mb-3">图例说明</h4>
        <div class="space-y-2">
          <div v-for="(cat, index) in categories" :key="index" class="flex items-center space-x-2">
            <span 
              class="w-3 h-3 rounded-full"
              :style="{ backgroundColor: categoryColors[index] }"
            ></span>
            <span class="text-sm text-gray-600">{{ cat.name }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 图谱展示区域 -->
    <div class="flex-1 bg-white rounded-xl shadow-sm overflow-hidden relative">
      <!-- 工具栏 -->
      <div class="absolute top-4 right-4 z-10 flex space-x-2">
        <el-button-group>
          <el-button size="small" @click="zoomIn">
            <el-icon><ZoomIn /></el-icon>
          </el-button>
          <el-button size="small" @click="zoomOut">
            <el-icon><ZoomOut /></el-icon>
          </el-button>
          <el-button size="small" @click="resetZoom">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </el-button-group>
        
        <el-button size="small" @click="toggleFullscreen">
          <el-icon><FullScreen /></el-icon>
        </el-button>
      </div>
      
      <!-- ECharts图谱 -->
      <div ref="chartRef" class="w-full h-full"></div>
      
      <!-- 加载中 -->
      <div v-if="loading" class="absolute inset-0 bg-white/80 flex items-center justify-center">
        <el-icon class="text-4xl text-blue-500 animate-spin"><Loading /></el-icon>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { useKnowledgeStore } from '@/stores/knowledge'

const knowledgeStore = useKnowledgeStore()
const kbName = computed(() => knowledgeStore.kbInfo.name)

const chartRef = ref(null)
let chartInstance = null

const searchKeyword = ref('')
const searchResults = ref([])
const centerNode = ref('')
const hopLevel = ref(2)
const nodeLimit = ref(1000)
const maxNodeLimit = ref(10000)  // 允许展示全部节点
const loading = ref(false)

const graphStats = ref({ nodes: 0, links: 0 })
const categories = ref([])
const categoryColors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4']

const handleSearch = async () => {
  if (!searchKeyword.value.trim()) {
    searchResults.value = []
    return
  }
  
  try {
    const res = await api.searchKnowledgeGraph(searchKeyword.value)
    if (res.code === 20000) {
      searchResults.value = res.data.nodes || []
    }
  } catch (error) {
    console.error('搜索失败:', error)
  }
}

const selectNode = (nodeName) => {
  centerNode.value = nodeName
  searchResults.value = []
  searchKeyword.value = ''
  loadSubgraph()
}

const loadSubgraph = async () => {
  if (!centerNode.value.trim()) {
    ElMessage.warning('请输入中心节点名称')
    return
  }
  
  loading.value = true
  try {
    const res = await api.getKnowledgeGraph({
      node: centerNode.value,
      hop: hopLevel.value
    })
    
    if (res.code === 20000) {
      renderGraph(res.data)
    } else {
      ElMessage.error(res.message || '加载失败')
    }
  } catch (error) {
    ElMessage.error('网络错误')
  } finally {
    loading.value = false
  }
}

const loadGlobalGraph = async () => {
  loading.value = true
  try {
    const res = await api.getKnowledgeGraph({
      limit: nodeLimit.value
    })
    
    if (res.code === 20000) {
      renderGraph(res.data)
    } else {
      ElMessage.error(res.message || '加载失败')
    }
  } catch (error) {
    ElMessage.error('网络错误')
  } finally {
    loading.value = false
  }
}

const renderGraph = (data) => {
  if (!chartRef.value) return
  
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }
  
  categories.value = data.categories || []
  graphStats.value = {
    nodes: data.nodes?.length || 0,
    links: data.links?.length || 0
  }
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.dataType === 'node') {
          return `<strong>${params.data.name}</strong>`
        } else if (params.dataType === 'edge') {
          return `${params.data.source} → ${params.data.name} → ${params.data.target}`
        }
        return ''
      }
    },
    legend: {
      data: categories.value.map(c => c.name),
      orient: 'vertical',
      left: 10,
      top: 20
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: data.nodes || [],
        links: data.links || [],
        categories: categories.value,
        roam: true,
        draggable: true,
        label: {
          show: true,
          position: 'right',
          formatter: '{b}',
          fontSize: 10
        },
        labelLayout: {
          hideOverlap: true
        },
        force: {
          repulsion: 200,
          edgeLength: [50, 150],
          gravity: 0.1
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 3
          }
        },
        lineStyle: {
          color: 'source',
          curveness: 0.1,
          opacity: 0.6
        },
        edgeLabel: {
          show: false,
          formatter: '{c}'
        }
      }
    ],
    color: categoryColors
  }
  
  chartInstance.setOption(option, true)
  
  // 点击事件
  chartInstance.off('click')
  chartInstance.on('click', (params) => {
    if (params.dataType === 'node') {
      centerNode.value = params.data.name
    }
  })
}

const zoomIn = () => {
  if (chartInstance) {
    const option = chartInstance.getOption()
    const zoom = (option.series[0].zoom || 1) * 1.2
    chartInstance.setOption({ series: [{ zoom }] })
  }
}

const zoomOut = () => {
  if (chartInstance) {
    const option = chartInstance.getOption()
    const zoom = (option.series[0].zoom || 1) / 1.2
    chartInstance.setOption({ series: [{ zoom }] })
  }
}

const resetZoom = () => {
  if (chartInstance) {
    chartInstance.setOption({ series: [{ zoom: 1, center: undefined }] })
  }
}

const toggleFullscreen = () => {
  const elem = chartRef.value?.parentElement
  if (elem) {
    if (document.fullscreenElement) {
      document.exitFullscreen()
    } else {
      elem.requestFullscreen()
    }
  }
}

const handleResize = () => {
  chartInstance?.resize()
}

const fetchMaxNodes = async () => {
  try {
    const res = await api.getKGStatistics()
    if (res.code === 20000 && res.data.total_nodes) {
      maxNodeLimit.value = res.data.total_nodes
    }
  } catch (error) {
    console.error('获取统计信息失败:', error)
  }
}

onMounted(() => {
  fetchMaxNodes()
  nextTick(() => {
    loadGlobalGraph()
  })
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})
</script>
