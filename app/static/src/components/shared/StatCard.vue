<script setup lang="ts">
defineProps<{
  label: string
  value: string | number
  subtext?: string
  subtextType?: 'positive' | 'negative' | 'neutral'
  trend?: number
  icon?: string
}>()

function formatTrend(trend: number): string {
  return `${trend > 0 ? '+' : ''}${trend.toFixed(1)}%`
}
</script>

<template>
  <div class="bg-white dark:bg-slate-800 rounded-xl p-6 border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow">
    <div class="flex items-start justify-between">
      <div>
        <p class="text-sm font-medium text-gray-500 dark:text-gray-400">
          {{ label }}<span
            v-if="subtext"
            class="font-medium"
            :class="{
              'text-green-500': subtextType === 'positive',
              'text-red-500': subtextType === 'negative',
              'text-gray-400 dark:text-gray-500': !subtextType || subtextType === 'neutral'
            }"
          > · {{ subtext }}</span><span
            v-if="trend !== undefined"
            class="font-medium"
            :class="trend > 0 ? 'text-red-500' : 'text-green-500'"
          > · {{ formatTrend(trend) }}</span>
        </p>
        <p class="mt-2 text-3xl font-bold text-gray-900 dark:text-gray-100">
          {{ value }}
        </p>
      </div>
      <div v-if="icon" class="p-3 bg-primary/10 rounded-lg">
        <component :is="icon" class="w-6 h-6 text-primary" />
      </div>
    </div>
  </div>
</template>
