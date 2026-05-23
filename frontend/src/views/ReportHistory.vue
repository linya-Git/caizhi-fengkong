<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const assessments = ref<any[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await api.get('/assess/history')
    assessments.value = res.data.assessments || []
  } catch {} finally {
    loading.value = false
  }
})

function startNew() {
  router.push('/assess')
}

function viewReport(a: any) {
  router.push({ name: 'report-detail', query: { id: a.id } })
}

function levelClass(level: string) {
  if (level === '低风险') return 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400'
  if (level === '中风险') return 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400'
  return 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
}

function formatDate(iso: string) {
  try {
    const d = new Date(iso)
    return `${d.getFullYear()}-${(d.getMonth() + 1).toString().padStart(2, '0')}-${d.getDate().toString().padStart(2, '0')} ${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
  } catch { return '' }
}
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white">AI 报告</h2>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">你的风险评估历史记录</p>
      </div>
      <button @click="startNew" class="px-4 py-2 bg-primary-600 text-white rounded-lg text-sm font-medium hover:bg-primary-700 transition-colors">
        ＋ 新评估
      </button>
    </div>

    <div v-if="loading" class="text-center py-20 text-gray-400">
      <div class="animate-spin w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full mx-auto mb-3"></div>
      加载中...
    </div>

    <div v-else-if="assessments.length === 0" class="text-center py-20">
      <p class="text-4xl mb-4">📋</p>
      <p class="text-lg text-gray-500 dark:text-gray-400 mb-4">暂无评估记录</p>
      <button @click="startNew" class="px-6 py-3 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors">
        开始第一次评估
      </button>
    </div>

    <div v-else class="space-y-3">
      <div
        v-for="a in assessments"
        :key="a.id"
        @click="viewReport(a)"
        class="bg-white dark:bg-gray-800 rounded-xl p-5 border border-gray-200 dark:border-gray-700 hover:shadow-lg hover:border-primary-300 dark:hover:border-primary-600 cursor-pointer transition-all"
      >
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs text-gray-400">{{ formatDate(a.created_at) }}</span>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-medium" :class="levelClass(a.risk_level)">{{ a.risk_level }}</span>
        </div>
        <div class="flex items-center gap-4">
          <div class="text-center">
            <p class="text-3xl font-bold text-primary-600 dark:text-primary-400">{{ a.total_score }}</p>
            <p class="text-xs text-gray-400 mt-0.5">评分</p>
          </div>
          <div class="flex-1 flex flex-wrap gap-2 text-xs text-gray-500 dark:text-gray-400">
            <span class="bg-gray-100 dark:bg-gray-700 px-2 py-0.5 rounded">{{ a.age_range }}</span>
            <span class="bg-gray-100 dark:bg-gray-700 px-2 py-0.5 rounded">月入 {{ a.monthly_income }}</span>
            <span class="bg-gray-100 dark:bg-gray-700 px-2 py-0.5 rounded">{{ a.risk_preference }}</span>
            <span class="bg-gray-100 dark:bg-gray-700 px-2 py-0.5 rounded">{{ a.investment_experience }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
