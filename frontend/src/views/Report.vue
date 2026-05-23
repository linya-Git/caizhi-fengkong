<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAssessment } from '@/stores/assessment'
import api from '@/api'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { RadarChart, PieChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

use([CanvasRenderer, RadarChart, PieChart, TitleComponent, TooltipComponent, LegendComponent])

const router = useRouter()
const { current, totalScore, riskLevel } = useAssessment()

const loading = ref(true)
const aiReport = ref('')
const radarData = ref<{ name: string; value: number }[]>([])
const portfolioData = ref<{ name: string; value: number }[]>([])
const error = ref('')

const radarOption = ref({})
const pieOption = ref({})

const levelColor = (level: string) => {
  if (level === '低风险') return 'text-green-500 bg-green-50 border-green-200'
  if (level === '中风险') return 'text-yellow-500 bg-yellow-50 border-yellow-200'
  return 'text-red-500 bg-red-50 border-red-200'
}

function buildRadarOption(data: { name: string; value: number }[]) {
  return {
    tooltip: {},
    radar: {
      indicator: data.map(d => ({ name: d.name, max: 10 })),
      shape: 'circle',
      center: ['50%', '55%'],
      radius: '65%',
    },
    series: [{
      type: 'radar',
      data: [{ value: data.map(d => d.value), name: '得分', areaStyle: { color: 'rgba(59,130,246,0.2)' }, lineStyle: { color: '#3B82F6' }, itemStyle: { color: '#3B82F6' } }],
    }],
  }
}

function buildPieOption(data: { name: string; value: number }[]) {
  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c}%' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      center: ['50%', '50%'],
      data,
      emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' } },
      label: { formatter: '{b}\n{d}%' },
    }],
  }
}

onMounted(async () => {
  if (!current.value) {
    // 没有评估数据，使用示例
    router.push('/assess')
    return
  }
  try {
    const res = await api.post('/report/generate', {
      ageRange: (current.value as any).ageRange,
      monthlyIncome: (current.value as any).monthlyIncome,
      monthlyDebt: (current.value as any).monthlyDebt,
      riskPreference: (current.value as any).riskPreference,
      investmentExperience: (current.value as any).investmentExperience,
      financialGoal: (current.value as any).financialGoal,
    })
    aiReport.value = res.data.ai_report
    radarData.value = res.data.chart_data.radar
    portfolioData.value = res.data.chart_data.portfolio
    radarOption.value = buildRadarOption(radarData.value)
    pieOption.value = buildPieOption(portfolioData.value)
  } catch (e: any) {
    error.value = e.response?.data?.detail || '报告生成失败'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold text-gray-900 dark:text-white">AI 风险报告</h2>
      <button @click="router.push('/assess')" class="text-sm text-primary-600 hover:underline">重新评估 →</button>
    </div>

    <div v-if="loading" class="text-center py-20">
      <div class="animate-spin w-10 h-10 border-4 border-primary-600 border-t-transparent rounded-full mx-auto mb-4"></div>
      <p class="text-gray-500 dark:text-gray-400">AI 正在分析你的数据...</p>
    </div>

    <div v-else-if="error" class="text-center py-20">
      <p class="text-red-500 mb-4">{{ error }}</p>
      <button @click="router.push('/assess')" class="text-primary-600 hover:underline">返回评估</button>
    </div>

    <div v-else class="space-y-6">
      <!-- 评分卡片 -->
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 flex items-center gap-6">
        <div class="text-center">
          <p class="text-5xl font-bold text-primary-600 dark:text-primary-400">{{ totalScore }}</p>
          <p class="text-sm text-gray-500 mt-1">综合评分</p>
        </div>
        <div class="flex-1">
          <div class="h-4 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
            <div
              class="h-full rounded-full transition-all"
              :style="{ width: totalScore + '%' }"
              :class="{
                'bg-green-500': riskLevel === '低风险',
                'bg-yellow-500': riskLevel === '中风险',
                'bg-red-500': riskLevel === '高风险',
              }"
            />
          </div>
          <div class="mt-2 flex items-center gap-2">
            <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border" :class="levelColor(riskLevel)">{{ riskLevel }}</span>
            <span class="text-sm text-gray-500">0-59 高风险 · 60-79 中风险 · 80-100 低风险</span>
          </div>
        </div>
      </div>

      <!-- AI 报告 -->
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">🤖 AI 分析报告</h3>
        <div class="prose prose-sm max-w-none text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">{{ aiReport }}</div>
      </div>

      <!-- 图表 -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">风险维度雷达图</h3>
          <VChart :option="radarOption" class="h-80" autoresize />
        </div>
        <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">推荐资产配置</h3>
          <VChart :option="pieOption" class="h-80" autoresize />
        </div>
      </div>

      <p class="text-center text-xs text-gray-400 dark:text-gray-500 pb-10">
        ⚠️ 以上内容由 AI 生成，仅供参考，不构成投资建议
      </p>
    </div>
  </div>
</template>
