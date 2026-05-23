import { ref, computed } from 'vue'

const isDark = ref(false)

export function useDark() {
  function toggle() {
    isDark.value = !isDark.value
    document.documentElement.classList.toggle('dark', isDark.value)
  }

  return { isDark: computed(() => isDark.value), toggle }
}
