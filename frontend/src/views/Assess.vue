<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { useAssessment } from '@/stores/assessment'

const router = useRouter()
const { save } = useAssessment()

const form = ref({
  ageRange: '',
  monthlyIncome: '',
  monthlyDebt: '',
  riskPreference: '',
  investmentExperience: '',
  financialGoal: '',
})

const previewScore = ref(0)
const previewLevel = ref('')
const submitting = ref(false)

const questions = [
  { key: 'ageRange', label: '年龄区间', options: ['18-25', '26-35', '36-45', '46-55', '55以上'] },
  { key: 'monthlyIncome', label: '月收入（元）', options: ['3000以下', '3000-6000', '6000-10000', '10000-15000', '15000以上'] },
  { key: 'monthlyDebt', label: '月负债（元）', options: ['1000以下', '1000-3000', '3000-5000', '5000-8000', '8000以上'] },
  { key: 'riskPreference', label: '风险偏好', options: ['保守型', '稳健型', '平衡型', '成长型', '激进型'] },
  { key: 'investmentExperience', label: '投资经验', options: ['无经验', '少量经验', '一般经验', '较丰富', '非常丰富'] },
  { key: 'financialGoal', label: '理财目标', options: ['资产保值', '稳健增值', '较高收益', '高额回报', '财富自由'] },
]

const optionValues: Record<string, string[]> = {
  ageRange: ['18-25', '26-35', '36-45', '46-55', '55以上'],
  monthlyIncome: ['3000', '6000', '10000', '15000', '20000'],
  monthlyDebt: ['1000', '3000', '5000', '8000', '12000'],
  riskPreference: ['保守型', '稳健型', '平衡型', '成长型', '激进型'],
  investmentExperience: ['无经验', '少量经验', '一般经验', '较丰富', '非常丰富'],
  financialGoal: ['资产保值', '稳健增值', '较高收益', '高额回报', '财富自由'],
}

// 是否有足够的维度来计算预览
const canPreview = computed(() => {
  return form.value.monthlyIncome && form.value.monthlyDebt &&
    form.value.riskPreference && form.value.investmentExperience
})

// 实时预览
watch([() => form.value.monthlyIncome, () => form.value.monthlyDebt, () => form.value.riskPreference, () => form.value.investmentExperience], async () => {
  if (canPreview.value) {
    try {
      const res = await api.post('/assess/preview', {
        monthlyIncome: form.value.monthlyIncome,
        monthlyDebt: form.value.monthlyDebt,
        riskPreference: form.value.riskPreference,
        investmentExperience: form.value.investmentExperience,
      })
      previewScore.value = res.data.total_score
      previewLevel.value = res.data.risk_level
    } catch {}
  }
}, { deep: true })

function selectOption(key: string, value: string, display: string) {
  ;(form.value as any)[key] = value
}

const levelColor = computed(() => {
  if (previewLevel.value === '低风险') return 'text-green-500'
  if (previewLevel.value === '中风险') return 'text-yellow-500'
  return 'text-red-500'
})

const levelBg = computed(() => {
  if (previewLevel.value === '低风险') return 'bg-green-50 border-green-200'
  if (previewLevel.value === '中风险') return 'bg-yellow-50 border-yellow-200'
  return 'bg-red-50 border-red-200'
})

async function submit() {
  submitting.value = true
  try {
    const res = await api.post('/assess/submit', {
      ageRange: form.value.ageRange,
      monthlyIncome: form.value.monthlyIncome,
      monthlyDebt: form.value.monthlyDebt,
      riskPreference: form.value.riskPreference,
      investmentExperience: form.value.investmentExperience,
      financialGoal: form.value.financialGoal,
    })
    save(form.value as any, res.data.total_score, res.data.risk_level)
    if (res.data.assessment_id) {
      router.push({ name: 'report-detail', query: { id: res.data.assessment_id } })
    } else {
      router.push('/report')
    }
  } catch (e: any) {
    alert(e.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-2">风险评估问卷</h2>
    <p class="text-gray-500 dark:text-gray-400 mb-8">完成以下 6 个维度的问题，系统将实时计算你的风险承受能力</p>

    <div class="space-y-8">
      <div v-for="q in questions" :key="q.key" class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">{{ q.label }}</h3>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="(opt, i) in q.options"
            :key="opt"
            @click="selectOption(q.key, optionValues[q.key][i], opt)"
            :class="[
              'px-4 py-2 rounded-lg text-sm font-medium transition-all',
              (form as any)[q.key] === optionValues[q.key][i]
                ? 'bg-primary-600 text-white shadow-md'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
            ]"
          >
            {{ opt }}
          </button>
        </div>
      </div>
    </div>

    <!-- 实时预览 -->
    <div v-if="canPreview" class="mt-8 bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
      <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">实时预估</h3>
      <div class="flex items-center gap-6">
        <div class="text-center">
          <p class="text-4xl font-bold text-primary-600 dark:text-primary-400">{{ previewScore }}</p>
          <p class="text-sm text-gray-500 mt-1">综合评分</p>
        </div>
        <div class="flex-1">
          <div class="h-3 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
            <div
              class="h-full rounded-full transition-all duration-500"
              :class="{
                'bg-green-500': previewLevel === '低风险',
                'bg-yellow-500': previewLevel === '中风险',
                'bg-red-500': previewLevel === '高风险',
              }"
              :style="{ width: previewScore + '%' }"
            />
          </div>
          <p class="text-sm mt-2 font-medium" :class="levelColor">{{ previewLevel }}</p>
        </div>
      </div>
    </div>

    <!-- 提交按钮 -->
    <div class="mt-8 mb-16">
      <button
        @click="submit"
        :disabled="submitting || !canPreview"
        class="w-full py-4 bg-primary-600 text-white rounded-xl font-medium text-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
      >
        {{ submitting ? '正在计算...' : '提交评估，生成 AI 报告' }}
      </button>
    </div>
  </div>
</template>
