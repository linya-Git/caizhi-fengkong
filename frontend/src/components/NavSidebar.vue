<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { useDark } from '@/stores/theme'
import { computed } from 'vue'

const route = useRoute()
const router = useRouter()
const { username, isLoggedIn, logout } = useAuth()
const { isDark, toggle: toggleDark } = useDark()

const navItems = [
  { path: '/', name: '首页', icon: '🏠' },
  { path: '/assess', name: '风险评估', icon: '📊' },
  { path: '/report', name: 'AI 报告', icon: '📋' },
  { path: '/chat', name: 'AI 对话', icon: '💬' },
  { path: '/settings', name: '系统设置', icon: '⚙️' },
]

function go(path: string) {
  router.push(path)
}
</script>

<template>
  <aside class="fixed left-0 top-0 h-full w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 flex flex-col z-30 transition-colors">
    <!-- Logo -->
    <div class="px-6 py-6 border-b border-gray-200 dark:border-gray-700">
      <h1 class="text-xl font-bold text-primary-600 dark:text-primary-400">财智风控</h1>
      <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">金融风险智能评估平台</p>
    </div>

    <!-- 导航 -->
    <nav class="flex-1 px-3 py-4 space-y-1">
      <button
        v-for="item in navItems"
        :key="item.path"
        @click="go(item.path)"
        :class="[
          'w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left transition-colors',
          route.path === item.path
            ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400 font-medium'
            : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700'
        ]"
      >
        <span class="text-lg">{{ item.icon }}</span>
        <span>{{ item.name }}</span>
      </button>
    </nav>

    <!-- 底部 -->
    <div class="px-4 py-4 border-t border-gray-200 dark:border-gray-700 space-y-2">
      <div v-if="isLoggedIn()" class="flex items-center justify-between text-sm text-gray-600 dark:text-gray-400">
        <span>👤 {{ username }}</span>
        <button @click="logout(); go('/login')" class="text-red-500 hover:underline text-xs">退出</button>
      </div>
      <div v-else class="flex gap-2">
        <button @click="go('/login')" class="flex-1 py-2 text-sm bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors">登录</button>
        <button @click="go('/register')" class="flex-1 py-2 text-sm border border-primary-600 text-primary-600 rounded-lg hover:bg-primary-50 dark:hover:bg-primary-900/30 transition-colors">注册</button>
      </div>
      <button @click="toggleDark" class="w-full py-2 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 transition-colors">
        {{ isDark ? '☀️ 浅色模式' : '🌙 深色模式' }}
      </button>
    </div>
  </aside>
</template>
