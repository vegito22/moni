import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import type { Toast, ToastType } from '@/types'

export const useAppStore = defineStore('app', () => {
  // State
  const darkMode = ref(false)
  const sidebarOpen = ref(false)
  const toasts = ref<Toast[]>([])
  let toastId = 0

  // Theme management
  function initTheme() {
    const savedTheme = localStorage.getItem('theme')
    if (savedTheme) {
      darkMode.value = savedTheme === 'dark'
    } else {
      darkMode.value = window.matchMedia('(prefers-color-scheme: dark)').matches
    }
    applyTheme()
  }

  function applyTheme() {
    if (darkMode.value) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }

  function toggleDarkMode() {
    darkMode.value = !darkMode.value
    localStorage.setItem('theme', darkMode.value ? 'dark' : 'light')
    applyTheme()
  }

  // Sidebar management
  function toggleSidebar() {
    sidebarOpen.value = !sidebarOpen.value
  }

  function closeSidebar() {
    sidebarOpen.value = false
  }

  // Toast management
  function showToast(message: string, type: ToastType = 'info', duration = 3000) {
    const id = ++toastId
    toasts.value.push({ id, message, type })

    setTimeout(() => {
      removeToast(id)
    }, duration)
  }

  function removeToast(id: number) {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  return {
    // State
    darkMode: computed(() => darkMode.value),
    sidebarOpen: computed(() => sidebarOpen.value),
    toasts: computed(() => toasts.value),

    // Actions
    initTheme,
    toggleDarkMode,
    toggleSidebar,
    closeSidebar,
    showToast,
    removeToast
  }
})
