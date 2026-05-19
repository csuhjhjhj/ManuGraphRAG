import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useChatStore = defineStore('chat', () => {
  // 按知识库分开存储对话记录
  const messagesByKB = ref({
    nuclear: [],
    rail: []
  })
  const relatedKnowledgeByKB = ref({
    nuclear: [],
    rail: []
  })
  
  // 当前知识库类型
  const currentKBType = ref('rail')
  
  // 当前知识库的消息和相关知识
  const messages = computed(() => messagesByKB.value[currentKBType.value] || [])
  const relatedKnowledge = computed(() => relatedKnowledgeByKB.value[currentKBType.value] || [])
  
  // 切换当前知识库
  const setCurrentKB = (kbType) => {
    currentKBType.value = kbType
  }
  
  // 添加消息
  const addMessage = (message) => {
    const kb = currentKBType.value
    if (!messagesByKB.value[kb]) messagesByKB.value[kb] = []
    messagesByKB.value[kb].push(message)
  }
  
  // 设置相关知识
  const setRelatedKnowledge = (knowledge) => {
    const kb = currentKBType.value
    if (!relatedKnowledgeByKB.value[kb]) relatedKnowledgeByKB.value[kb] = []
    relatedKnowledgeByKB.value[kb] = knowledge
  }
  
  // 清空当前知识库的聊天
  const clearChat = () => {
    const kb = currentKBType.value
    messagesByKB.value[kb] = []
    relatedKnowledgeByKB.value[kb] = []
  }
  
  // 获取历史消息（用于API调用）
  const getHistory = (limit = 10) => {
    return messages.value.slice(-limit).map(m => ({
      role: m.role,
      content: m.content
    }))
  }
  
  return {
    messagesByKB,
    relatedKnowledgeByKB,
    currentKBType,
    messages,
    relatedKnowledge,
    setCurrentKB,
    addMessage,
    setRelatedKnowledge,
    clearChat,
    getHistory
  }
}, {
  // 持久化配置 - 使用localStorage
  persist: {
    key: 'chat-history',
    storage: localStorage,
    paths: ['messagesByKB', 'relatedKnowledgeByKB', 'currentKBType']
  }
})
