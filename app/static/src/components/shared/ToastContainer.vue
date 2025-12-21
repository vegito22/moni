<script setup lang="ts">
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()

function getToastClasses(type: string) {
  switch (type) {
    case 'success':
      return 'bg-green-500'
    case 'error':
      return 'bg-red-500'
    default:
      return 'bg-blue-500'
  }
}

function getToastIcon(type: string) {
  switch (type) {
    case 'success':
      return '✓'
    case 'error':
      return '✗'
    default:
      return 'ℹ'
  }
}
</script>

<template>
  <Teleport to="body">
    <div class="fixed bottom-5 right-5 z-50 flex flex-col gap-2">
      <TransitionGroup
        enter-active-class="transition-all duration-300 ease-out"
        enter-from-class="opacity-0 translate-y-4"
        enter-to-class="opacity-100 translate-y-0"
        leave-active-class="transition-all duration-200 ease-in"
        leave-from-class="opacity-100 translate-y-0"
        leave-to-class="opacity-0 translate-y-4"
      >
        <div
          v-for="toast in appStore.toasts"
          :key="toast.id"
          :class="[
            'px-4 py-3 rounded-lg shadow-lg text-white flex items-center gap-2',
            getToastClasses(toast.type)
          ]"
        >
          <span class="text-lg">{{ getToastIcon(toast.type) }}</span>
          <span>{{ toast.message }}</span>
          <button
            @click="appStore.removeToast(toast.id)"
            class="ml-2 hover:opacity-75"
          >
            ×
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>
