import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api/index'

export const useKnowledgeStore = defineStore('knowledge', () => {
  const currentKB = ref('rail')
  const kbInfo = ref({
    type: 'rail',
    name: '轨道车辆知识库',
    description: '轨道车辆制造工艺相关知识',
    total_triples: 0,
    total_entities: 0
  })
  const knowledgeBases = ref([
    { type: 'nuclear', name: '核材料知识库', description: '核燃料元件、核材料制造工艺相关知识' },
    { type: 'rail', name: '轨道车辆知识库', description: '轨道车辆制造工艺相关知识' }
  ])

  const loadKBList = async () => {
    try {
      const res = await api.getKBList()
      if (res.code === 20000 && res.data) {
        knowledgeBases.value = res.data.knowledgeBases || knowledgeBases.value
        currentKB.value = res.data.current || 'rail'
      }
    } catch (error) {
      console.log('Load KB list failed:', error)
    }
  }

  const loadKBInfo = async () => {
    try {
      const res = await api.getKBInfo()
      if (res.code === 20000 && res.data) {
        kbInfo.value = res.data
        currentKB.value = res.data.type
      }
    } catch (error) {
      console.log('Load KB info failed:', error)
    }
  }

  const switchKB = async (kbType) => {
    try {
      const res = await api.switchKB({ type: kbType })
      if (res.code === 20000 && res.data) {
        currentKB.value = kbType
        kbInfo.value = res.data
        return { success: true, message: res.message }
      }
      return { success: false, message: '切换失败' }
    } catch (error) {
      return { success: false, message: '切换知识库失败' }
    }
  }

  const getKBName = () => {
    const kb = knowledgeBases.value.find(k => k.type === currentKB.value)
    return kb ? kb.name : '未知知识库'
  }

  return {
    currentKB,
    kbInfo,
    knowledgeBases,
    loadKBList,
    loadKBInfo,
    switchKB,
    getKBName
  }
})
