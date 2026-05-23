<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { RadarChart, PieChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

use([CanvasRenderer, RadarChart, PieChart, TitleComponent, TooltipComponent, LegendComponent])

const route = useRoute()
const router = useRouter()
const loading = ref(true)
const error = ref('')
const report = ref<any>(null)
const radarOption = ref({})
const pieOption = ref({})

onMounted(async () => {
  const id = route.query.id
  if (!id) {
    router.push('/report')
    return
  }
  try {
    const res = await api.get(`/assess/detail/${id}`)
    report.value = res.data
    radarOption.value = buildRadar(res.data.radar || [])
    pieOption.value = buildPie(res.data.portfolio || [])
  } catch (e: any) {
    error.value = '加载报告失败'
  } finally {
    loading.value = false
  }
})

function buildRadar(data: any[]) {
  return {
    tooltip: {},
    radar: {
      indicator: data.map((d: any) => ({ name: d.name, max: 10 })),
      shape: 'circle',
      radius: '65%',
    },
    series: [{
      type: 'radar',
      data: [{ value: data.map((d: any) => d.value), name: '得分', areaStyle: { color: 'rgba(59,130,246,0.2)' }, lineStyle: { color: '#3B82F6' }, itemStyle: { color: '#3B82F6' } }],
    }],
  }
}

function buildPie(data: any[]) {
  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c}%' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      data,
      label: { formatter: '{b}\n{d}%' },
    }],
  }
}

function levelClass(level: string) {
  if (level === '低风险') return 'text-green-500'
  if (level === '中风险') return 'text-yellow-500'
  return 'text-red-500'
}
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold text-gray-900 dark:text-white">评估报告详情</h2>
      <button @click="router.push('/report')" class="text-sm text-primary-600 hover:underline">← 返回列表</button>
    </div>

    <div v-if="loading" class="text-center py-20">
      <div class="animate-spin w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full mx-auto mb-4"></div>
      加载中...
    </div>

    <div v-else-if="error" class="text-center py-20 text-red-500">{{ error }}</div>

    <div v-else class="space-y-6">
      <div class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 flex items-center gap-6">
        <div class="text-center">
          <p class="text-5xl font-bold text-primary-600 dark:text-primary-400">{{ report?.total_score }}</p>
          <p class="text-sm text-gray-500 mt-1">综合评分</p>
        </div>
        <div class="flex-1">
          <div class="h-4 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
            <div class="h-full rounded-full" :class="{
              'bg-green-500': report?.risk_level === '低风险',
              'bg-yellow-500': report?.risk_level === '中风险',
              'bg-red-500': report?.risk_level === '高风险',
            }" :style="{ width: report?.total_score + '%' }" />
          </div>
          <p class="text-sm mt-2 font-medium" :class="levelClass(report?.risk_level)">{{ report?.risk_level }}</p>
        </div>
      </div>

      <div v-if="report?.ai_report" class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">🤖 AI 分析报告</h3>
        <div class="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">{{ report.ai_report }}</div>
      </div>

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
    </div>
  </div>
</template>
