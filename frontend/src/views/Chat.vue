<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { useChat } from '@/stores/chat'
import api from '@/api'

const { messages, loadHistory, addMessage, clear: clearStore } = useChat()
const input = ref('')
const loading = ref(false)
const chatContainer = ref<HTMLElement | null>(null)
const showHistory = ref(false)

// 历史消息（从 API 加载）
interface HistoryItem {
  id: number
  role: string
  content: string
  created_at: string
}
const historyList = ref<HistoryItem[]>([])

// 按时间间隔分组对话
interface Session {
  time: string
  preview: string
  messages: HistoryItem[]
}
const sessions = ref<Session[]>([])

onMounted(async () => {
  await loadHistory()
  loadHistoryList()
  scrollToBottom()
})

async function loadHistoryList() {
  try {
    const res = await api.get('/chat/history')
    historyList.value = (res.data.messages || []).map((m: any, i: number) => ({ ...m, id: i }))
    groupSessions()
  } catch {}
}

function groupSessions() {
  const list = historyList.value
  if (!list.length) { sessions.value = []; return }
  const result: Session[] = []
  let current: HistoryItem[] = []
  for (let i = list.length - 1; i >= 0; i--) {
    const curr = list[i]
    if (current.length === 0) {
      current.push(curr)
    } else {
      const last = current[current.length - 1]
      const diff = new Date(curr.created_at).getTime() - new Date(last.created_at).getTime()
      if (Math.abs(diff) < 300000) { // 5分钟内算同一会话
        current.push(curr)
      } else {
        result.push(buildSession(current))
        current = [curr]
      }
    }
  }
  if (current.length) result.push(buildSession(current))
  sessions.value = result.reverse() // 最新在前
}

function buildSession(items: HistoryItem[]): Session {
  const first = items[items.length - 1]
  return {
    time: formatTime(first.created_at),
    preview: items[items.length - 1].content.slice(0, 40),
    messages: [...items].reverse(),
  }
}

function openSession(session: Session) {
  clearStore()
  for (const m of session.messages) {
    addMessage(m.role as 'user' | 'ai', m.content)
  }
  showHistory.value = false
  scrollToBottom()
}

function newChat() {
  clearStore()
  showHistory.value = false
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

async function send() {
  const text = input.value.trim()
  if (!text || loading.value) return
  addMessage('user', text)
  input.value = ''
  scrollToBottom()

  const idx = messages.value.length
  addMessage('ai', '')

  loading.value = true
  try {
    const token = localStorage.getItem('access_token') || ''
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: JSON.stringify({ message: text }),
    })
    const reader = response.body?.getReader()
    if (!reader) throw new Error('No reader')
    const decoder = new TextDecoder()
    let buffer = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          try {
            const parsed = JSON.parse(data)
            messages.value[idx].content += parsed.data || parsed
          } catch {
            messages.value[idx].content += data
          }
        }
      }
      scrollToBottom()
    }
    loadHistoryList()
  } catch {
    messages.value[idx].content = '抱歉，AI 服务暂时不可用。'
  } finally {
    loading.value = false
  }
}

const sampleQuestions = ['如何评估我的风险承受能力？', '推荐适合新手的理财产品', '什么是资产配置？']

function formatTime(iso: string) {
  try {
    const d = new Date(iso)
    const month = (d.getMonth() + 1).toString().padStart(2, '0')
    const day = d.getDate().toString().padStart(2, '0')
    const h = d.getHours().toString().padStart(2, '0')
    const m = d.getMinutes().toString().padStart(2, '0')
    return `${month}-${day} ${h}:${m}`
  } catch { return '' }
}
</script>

<template>
  <div class="max-w-5xl mx-auto h-[calc(100vh-8rem)] flex gap-4">
    <!-- 历史面板 -->
    <transition name="slide">
      <div v-if="showHistory" class="w-80 flex-shrink-0 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 flex flex-col overflow-hidden">
        <div class="px-4 py-3 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between">
          <h3 class="font-semibold text-gray-900 dark:text-white text-sm">历史对话</h3>
          <button @click="showHistory = false" class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 text-xl leading-none">&times;</button>
        </div>
        <div class="flex-1 overflow-y-auto p-3 space-y-2">
          <div v-if="sessions.length === 0" class="text-center py-12 text-sm text-gray-400">
            <p class="text-2xl mb-2">📭</p>
            <p>暂无历史对话</p>
          </div>
          <div
            v-for="(session, i) in sessions"
            :key="i"
            @click="openSession(session)"
            class="p-3 rounded-xl bg-gray-50 dark:bg-gray-700/50 hover:bg-primary-50 dark:hover:bg-primary-900/20 cursor-pointer transition-colors border border-transparent hover:border-primary-200 dark:hover:border-primary-700"
          >
            <p class="text-xs text-gray-400 mb-1">{{ session.time }}</p>
            <p class="text-sm text-gray-700 dark:text-gray-300 truncate">{{ session.preview }}</p>
            <p class="text-xs text-gray-400 mt-1">{{ session.messages.length }} 条消息</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- 主聊天区 -->
    <div class="flex-1 flex flex-col min-w-0">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white">AI 理财顾问</h2>
        <div class="flex gap-2">
          <button
            @click="showHistory = !showHistory; if (showHistory) loadHistoryList()"
            :class="[
              'px-3 py-1.5 rounded-lg text-sm transition-colors',
              showHistory
                ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600'
            ]"
          >
            📋 历史
          </button>
          <button
            @click="newChat"
            class="px-3 py-1.5 rounded-lg text-sm bg-primary-600 text-white hover:bg-primary-700 transition-colors"
          >
            ＋ 新建对话
          </button>
        </div>
      </div>

      <div ref="chatContainer" class="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
        <div v-if="messages.length === 0" class="text-center py-20 text-gray-400 dark:text-gray-500">
          <p class="text-4xl mb-4">💬</p>
          <p class="text-lg">你好！我是财智风控 AI 助手</p>
          <p class="text-sm mt-2">可以问我关于投资、理财、风险管理的问题</p>
          <div class="mt-6 flex flex-wrap gap-2 justify-center">
            <button
              v-for="q in sampleQuestions"
              :key="q"
              @click="input = q; send()"
              class="px-3 py-1.5 text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 rounded-full hover:bg-primary-100 dark:hover:bg-primary-900/30 hover:text-primary-600 dark:hover:text-primary-400 transition-colors"
            >
              {{ q }}
            </button>
          </div>
        </div>

        <div v-for="(msg, i) in messages" :key="i" :class="['flex gap-3', msg.role === 'user' ? 'justify-end' : '']">
          <div :class="[
            'max-w-[75%] rounded-2xl px-4 py-3',
            msg.role === 'user'
              ? 'bg-primary-600 text-white rounded-br-md'
              : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-bl-md'
          ]">
            <p class="text-sm whitespace-pre-wrap leading-relaxed">{{ msg.content || (loading && i === messages.length - 1 ? '思考中...' : '') }}</p>
          </div>
        </div>
      </div>

      <div class="flex gap-3">
        <input v-model="input" type="text" placeholder="输入你的问题..." class="flex-1 px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all" @keyup.enter="send" :disabled="loading" />
        <button @click="send" :disabled="loading || !input.trim()" class="px-6 py-3 bg-primary-600 text-white rounded-xl font-medium hover:bg-primary-700 disabled:opacity-50 transition-all">
          {{ loading ? '...' : '发送' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.2s ease; }
.slide-enter-from, .slide-leave-to { width: 0; opacity: 0; overflow: hidden; }
</style>
