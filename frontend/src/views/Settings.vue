<script setup lang="ts">
import { ref } from 'vue'
import { useDark } from '@/stores/theme'
import { useAuth } from '@/stores/auth'

const { isDark, toggle: toggleDark } = useDark()
const { isLoggedIn, username, logout } = useAuth()
const fontSize = ref(localStorage.getItem('fontSize') || 'medium')

function setFontSize(size: string) {
  fontSize.value = size
  localStorage.setItem('fontSize', size)
  const sizes: Record<string, string> = { small: '14px', medium: '16px', large: '18px' }
  document.documentElement.style.fontSize = sizes[size] || '16px'
}
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-8">系统设置</h2>

    <div class="space-y-6">
      <!-- 账户信息 -->
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">账户</h3>
        <template v-if="isLoggedIn()">
          <p class="text-gray-700 dark:text-gray-300">当前用户：<span class="font-medium">{{ username }}</span></p>
          <button @click="logout()" class="mt-3 px-4 py-2 text-sm text-red-600 border border-red-300 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors">退出登录</button>
        </template>
        <p v-else class="text-gray-500 dark:text-gray-400">未登录，部分功能受限</p>
      </div>

      <!-- 外观 -->
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">外观</h3>

        <div class="flex items-center justify-between py-2">
          <span class="text-gray-700 dark:text-gray-300">深色模式</span>
          <button @click="toggleDark" :class="['relative w-12 h-6 rounded-full transition-colors', isDark ? 'bg-primary-600' : 'bg-gray-300']">
            <span :class="['absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform', isDark ? 'translate-x-6' : 'translate-x-0.5']" />
          </button>
        </div>

        <div class="flex items-center justify-between py-2 mt-2">
          <span class="text-gray-700 dark:text-gray-300">字体大小</span>
          <div class="flex gap-1">
            <button
              v-for="s in [{ key: 'small', label: '小' }, { key: 'medium', label: '中' }, { key: 'large', label: '大' }]"
              :key="s.key"
              @click="setFontSize(s.key)"
              :class="['px-3 py-1 rounded text-sm transition-colors', fontSize === s.key ? 'bg-primary-600 text-white' : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600']"
            >
              {{ s.label }}
            </button>
          </div>
        </div>
      </div>

      <!-- 关于 -->
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">关于</h3>
        <div class="text-sm text-gray-600 dark:text-gray-400 space-y-1">
          <p>财智风控 v2.0.0</p>
          <p>技术栈：FastAPI + Vue 3 + PostgreSQL + Docker</p>
          <p>AI 模型：DeepSeek-R1 (7B) 本地部署</p>
          <p class="mt-3">广东财经大学双百工程实践项目 ©2026</p>
        </div>
      </div>
    </div>
  </div>
</template>
