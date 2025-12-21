import { computed } from 'vue'
import { useAppStore } from '@/stores/app'
import type { ToastType } from '@/types'

export function useToast() {
  const appStore = useAppStore()

  const toasts = computed(() => appStore.toasts)

  function showToast(message: string, type: ToastType = 'info', duration = 3000) {
    appStore.showToast(message, type, duration)
  }

  function success(message: string, duration = 3000) {
    showToast(message, 'success', duration)
  }

  function error(message: string, duration = 3000) {
    showToast(message, 'error', duration)
  }

  function info(message: string, duration = 3000) {
    showToast(message, 'info', duration)
  }

  return {
    toasts,
    showToast,
    success,
    error,
    info
  }
}
