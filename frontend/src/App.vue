<script setup lang="ts">
import { useDark } from '@/stores/theme'
import NavSidebar from '@/components/NavSidebar.vue'

const { isDark } = useDark()
</script>

<template>
  <div :class="{ dark: isDark }">
    <div class="flex min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 transition-colors">
      <NavSidebar />
      <main class="flex-1 ml-64 p-8">
        <router-view />
      </main>
    </div>
  </div>
</template>
