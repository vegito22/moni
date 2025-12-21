<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  searchValue: string
  categoryValue: string
  monthValue: string
  categories: string[]
}>()

const emit = defineEmits<{
  'update:searchValue': [value: string]
  'update:categoryValue': [value: string]
  'update:monthValue': [value: string]
  clear: []
}>()

const localSearch = ref(props.searchValue)
let debounceTimer: ReturnType<typeof setTimeout> | null = null

// Debounced search
watch(localSearch, (value) => {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    emit('update:searchValue', value)
  }, 300)
})

// Sync from props
watch(() => props.searchValue, (value) => {
  localSearch.value = value
})

function clearSearch() {
  localSearch.value = ''
  emit('update:searchValue', '')
}
</script>

<template>
  <div class="bg-gray-50 dark:bg-slate-900 rounded-xl p-4 mb-6 border border-gray-200 dark:border-slate-700">
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <!-- Search Input -->
      <div class="relative">
        <label class="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
          Search
        </label>
        <div class="relative">
          <input
            v-model="localSearch"
            type="text"
            placeholder="Search transactions..."
            class="w-full pl-10 pr-10 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
          <svg
            class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <button
            v-if="localSearch"
            @click="clearSearch"
            class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Category Filter -->
      <div>
        <label class="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
          Category
        </label>
        <select
          :value="categoryValue"
          @change="emit('update:categoryValue', ($event.target as HTMLSelectElement).value)"
          class="w-full py-2 px-3 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
        >
          <option value="">All Categories</option>
          <option v-for="cat in categories" :key="cat" :value="cat">
            {{ cat }}
          </option>
        </select>
      </div>

      <!-- Month Filter -->
      <div>
        <label class="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
          Month
        </label>
        <input
          type="month"
          :value="monthValue"
          @change="emit('update:monthValue', ($event.target as HTMLInputElement).value)"
          class="w-full py-2 px-3 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
        />
      </div>

      <!-- Clear Button -->
      <div class="flex items-end">
        <button
          @click="emit('clear')"
          class="w-full py-2 px-4 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-slate-700 transition-colors"
        >
          Clear Filters
        </button>
      </div>
    </div>
  </div>
</template>
