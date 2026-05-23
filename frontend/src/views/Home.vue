<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'

const router = useRouter()
const { isLoggedIn } = useAuth()
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <!-- 欢迎区域 -->
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-gray-900 dark:text-white">
        欢迎使用财智风控
      </h2>
      <p class="mt-2 text-gray-600 dark:text-gray-400">
        基于 AI 的金融风险智能评估平台，3 分钟了解你的风险承受能力
      </p>
    </div>

    <!-- 快速入口 -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
      <div
        @click="router.push('/assess')"
        class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 hover:shadow-lg hover:border-primary-300 dark:hover:border-primary-600 cursor-pointer transition-all"
      >
        <div class="text-3xl mb-3">📊</div>
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-1">风险评估</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400">6 维度问卷，实时计算风险等级</p>
      </div>

      <div
        @click="router.push('/report')"
        class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 hover:shadow-lg hover:border-primary-300 dark:hover:border-primary-600 cursor-pointer transition-all"
      >
        <div class="text-3xl mb-3">🤖</div>
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-1">AI 报告</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400">DeepSeek 大模型生成专业分析报告</p>
      </div>

      <div
        @click="router.push('/chat')"
        class="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 hover:shadow-lg hover:border-primary-300 dark:hover:border-primary-600 cursor-pointer transition-all"
      >
        <div class="text-3xl mb-3">💬</div>
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-1">AI 对话</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400">智能理财顾问，随时解答你的疑问</p>
      </div>
    </div>

    <!-- 特性说明 -->
    <div class="bg-white dark:bg-gray-800 rounded-xl p-8 border border-gray-200 dark:border-gray-700">
      <h3 class="text-xl font-semibold text-gray-900 dark:text-white mb-6">为什么选择财智风控？</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="flex gap-4">
          <span class="text-2xl">🔒</span>
          <div>
            <h4 class="font-medium text-gray-900 dark:text-white mb-1">本地 AI，数据不出境</h4>
            <p class="text-sm text-gray-500 dark:text-gray-400">使用本地部署的 DeepSeek 大模型，所有数据本地处理</p>
          </div>
        </div>
        <div class="flex gap-4">
          <span class="text-2xl">⚡</span>
          <div>
            <h4 class="font-medium text-gray-900 dark:text-white mb-1">秒级评估，即时反馈</h4>
            <p class="text-sm text-gray-500 dark:text-gray-400">提交问卷即刻获得评分和 AI 分析，无需等待</p>
          </div>
        </div>
        <div class="flex gap-4">
          <span class="text-2xl">📈</span>
          <div>
            <h4 class="font-medium text-gray-900 dark:text-white mb-1">可视化分析</h4>
            <p class="text-sm text-gray-500 dark:text-gray-400">雷达图、资产配置饼图，数据一目了然</p>
          </div>
        </div>
        <div class="flex gap-4">
          <span class="text-2xl">🎯</span>
          <div>
            <h4 class="font-medium text-gray-900 dark:text-white mb-1">个性化建议</h4>
            <p class="text-sm text-gray-500 dark:text-gray-400">根据你的风险偏好和目标，提供定制化理财方案</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 版权 -->
    <p class="text-center text-xs text-gray-400 dark:text-gray-500 mt-10">
      广东财经大学双百工程实践项目 ©2026
    </p>
  </div>
</template>
