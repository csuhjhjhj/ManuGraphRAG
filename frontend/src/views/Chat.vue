<template>
  <div class="h-full flex gap-6 fade-in">
    <!-- 聊天主区域 -->
    <div class="flex-1 bg-white rounded-xl shadow-sm flex flex-col">
      <!-- 聊天头部 -->
      <div class="p-4 border-b flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 bg-blue-500 rounded-xl flex items-center justify-center">
            <el-icon class="text-white text-xl"><ChatDotRound /></el-icon>
          </div>
          <div>
            <h3 class="font-semibold text-gray-800">工艺智能助手</h3>
            <p class="text-xs text-gray-500">当前知识库: {{ kbName }}</p>
          </div>
        </div>
        <el-button type="danger" plain size="small" @click="clearChat">
          <el-icon class="mr-1"><Delete /></el-icon>
          清空对话
        </el-button>
      </div>
      
      <!-- 聊天内容 -->
      <div ref="chatContainerRef" class="flex-1 overflow-y-auto p-4 space-y-4">
        <!-- 欢迎消息 -->
        <div v-if="messages.length === 0" class="text-center py-12">
          <el-icon class="text-6xl text-gray-300 mb-4"><ChatDotRound /></el-icon>
          <h3 class="text-lg font-medium text-gray-600 mb-2">开始对话</h3>
          <p class="text-gray-400 mb-6">{{ welcomeText }}</p>
          <div class="flex flex-wrap justify-center gap-2">
            <el-tag 
              v-for="q in quickQuestions" 
              :key="q"
              class="cursor-pointer"
              @click="sendQuickQuestion(q)"
            >
              {{ q }}
            </el-tag>
          </div>
        </div>
        
        <!-- 消息列表 -->
        <div
          v-for="(msg, index) in messages"
          :key="index"
          :class="['flex', msg.role === 'user' ? 'justify-end' : 'justify-start']"
        >
          <div :class="['chat-message', msg.role]">
            <div v-if="msg.role === 'assistant'" class="markdown-body" v-html="renderMarkdown(msg.content)"></div>
            <div v-else>{{ msg.content }}</div>
          </div>
        </div>
        
        <!-- 加载中 -->
        <div v-if="loading" class="flex justify-start">
          <div class="chat-message assistant">
            <div class="flex items-center space-x-2">
              <el-icon class="animate-spin"><Loading /></el-icon>
              <span>思考中...</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="p-4 border-t">
        <div class="flex space-x-3">
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="2"
            :placeholder="inputPlaceholder"
            resize="none"
            @keydown.enter.exact.prevent="sendMessage"
          />
          <el-button 
            type="primary" 
            :loading="loading"
            :disabled="!inputText.trim()"
            @click="sendMessage"
          >
            <el-icon><Promotion /></el-icon>
            发送
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 相关知识侧边栏 -->
    <div class="w-80 bg-white rounded-xl shadow-sm flex flex-col">
      <div class="p-4 border-b">
        <h3 class="font-semibold text-gray-800">相关知识</h3>
        <p class="text-xs text-gray-500 mt-1">基于知识图谱的相关内容</p>
      </div>
      
      <div class="flex-1 overflow-y-auto p-4">
        <div v-if="relatedKnowledge.length === 0" class="text-center py-8 text-gray-400">
          <el-icon class="text-4xl mb-2"><Document /></el-icon>
          <p>暂无相关知识</p>
        </div>
        
        <div v-if="relatedKnowledge.length > 0" class="space-y-3">
          <div
            v-for="(item, index) in relatedKnowledge"
            :key="index"
            class="p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
            @click="askAbout(item.subject)"
          >
            <div class="flex items-center space-x-2 mb-1">
              <el-tag size="small" type="primary">{{ item.predicate }}</el-tag>
            </div>
            <p class="text-sm font-medium text-gray-800">{{ item.subject }}</p>
            <p class="text-xs text-gray-500 mt-1 line-clamp-2">{{ item.object }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, computed, watch } from 'vue'
import { marked } from 'marked'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { useChatStore } from '@/stores/chat'
import { useKnowledgeStore } from '@/stores/knowledge'

// 使用聊天store保持历史
const chatStore = useChatStore()
const knowledgeStore = useKnowledgeStore()
const kbName = computed(() => knowledgeStore.kbInfo.name)

// 同步知识库类型到chatStore
chatStore.setCurrentKB(knowledgeStore.currentKB)
watch(() => knowledgeStore.currentKB, (val) => {
  chatStore.setCurrentKB(val)
})

const inputText = ref('')
const loading = ref(false)
const chatContainerRef = ref(null)

// 从store获取消息和相关知识
const messages = computed(() => chatStore.messages)
const relatedKnowledge = computed(() => chatStore.relatedKnowledge)

// 根据知识库显示不同的欢迎文本和placeholder
const welcomeText = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return '您可以询问关于核材料制造工艺的问题'
  }
  return '您可以询问关于轨道车辆制造工艺的问题'
})

const inputPlaceholder = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return '请输入您的问题，例如：什么是燃料元件？'
  }
  return '请输入您的问题，例如：什么是转向架？'
})

// 根据知识库显示不同的快捷问题
const quickQuestions = computed(() => {
  if (knowledgeStore.currentKB === 'nuclear') {
    return [
      '什么是燃料元件？',
      'UO2芯块的制造工艺是什么？',
      '包壳管有哪些材料要求？',
      '燃料棒的焊接工艺是什么？'
    ]
  }
  return [
    '什么是转向架？',
    '车体的结构组成有哪些？',
    '焊接工艺有哪些要求？',
    '铝合金车体的特点是什么？'
  ]
})

// 配置marked，禁用自动添加横线
marked.setOptions({
  breaks: false,
  gfm: true
})

const renderMarkdown = (text) => {
  if (!text) return ''
  // 清理可能导致横线的内容
  let cleaned = text.replace(/^---+$/gm, '')
  cleaned = cleaned.replace(/^\*\*\*+$/gm, '')
  cleaned = cleaned.replace(/^___+$/gm, '')
  return marked(cleaned)
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainerRef.value) {
      chatContainerRef.value.scrollTop = chatContainerRef.value.scrollHeight
    }
  })
}

const sendMessage = async () => {
  const text = inputText.value.trim()
  if (!text || loading.value) return
  
  // 添加用户消息到store
  chatStore.addMessage({
    role: 'user',
    content: text
  })
  inputText.value = ''
  scrollToBottom()
  
  // 发送请求
  loading.value = true
  try {
    const history = chatStore.getHistory(10)
    
    const res = await api.chat({
      question: text,
      history: history.slice(0, -1)
    })
    
    if (res.code === 20000) {
      chatStore.addMessage({
        role: 'assistant',
        content: res.data.answer
      })
      chatStore.setRelatedKnowledge(res.data.relatedKnowledge || [])
    } else {
      ElMessage.error(res.message || '请求失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
    console.error(error)
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const sendQuickQuestion = (question) => {
  inputText.value = question
  sendMessage()
}

const askAbout = (subject) => {
  inputText.value = `请介绍一下${subject}`
  sendMessage()
}

const clearChat = () => {
  chatStore.clearChat()
}
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
