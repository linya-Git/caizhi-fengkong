import { ref } from 'vue'
import api from '@/api'

interface Message {
  role: 'user' | 'ai'
  content: string
}

const messages = ref<Message[]>(loadFromStorage())
const loaded = ref(false)

function storageKey() {
  return `caizhi_chat_${localStorage.getItem('username') || 'guest'}`
}

function loadFromStorage(): Message[] {
  try {
    return JSON.parse(localStorage.getItem(storageKey()) || '[]')
  } catch { return [] }
}

function saveToStorage() {
  localStorage.setItem(storageKey(), JSON.stringify(messages.value.slice(-50)))
}

export function useChat() {
  async function loadHistory() {
    if (loaded.value) return
    loaded.value = true
    try {
      const res = await api.get('/chat/history')
      if (res.data.messages?.length) {
        messages.value = res.data.messages
        saveToStorage()
      }
    } catch {}
  }

  function addMessage(role: 'user' | 'ai', content: string) {
    messages.value.push({ role, content })
    saveToStorage()
  }

  function clear() {
    messages.value = []
    loaded.value = false
    localStorage.removeItem(storageKey())
  }

  return { messages, loaded, loadHistory, addMessage, clear }
}
