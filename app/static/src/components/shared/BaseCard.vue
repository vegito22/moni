<script setup lang="ts">
defineProps<{
  gradient?: boolean
  gradientFrom?: string
  gradientTo?: string
  noPadding?: boolean
}>()
</script>

<template>
  <div
    :class="[
      'rounded-xl shadow-sm border transition-shadow',
      gradient
        ? 'text-white border-transparent'
        : 'bg-white dark:bg-slate-800 border-gray-200 dark:border-slate-700 hover:shadow-md',
      noPadding ? '' : 'p-6'
    ]"
    :style="gradient ? `background: linear-gradient(135deg, ${gradientFrom || '#2563eb'}, ${gradientTo || '#1e40af'})` : undefined"
  >
    <slot />
  </div>
</template>
