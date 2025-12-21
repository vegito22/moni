import { computed } from 'vue'
import { useAppStore } from '@/stores/app'

export function useTheme() {
  const appStore = useAppStore()

  const darkMode = computed(() => appStore.darkMode)

  function toggleTheme() {
    appStore.toggleDarkMode()
  }

  function initTheme() {
    appStore.initTheme()
  }

  return {
    darkMode,
    toggleTheme,
    initTheme
  }
}
