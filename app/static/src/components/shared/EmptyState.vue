<script setup lang="ts">
defineProps<{
  title?: string
  message: string
  actionLabel?: string
  icon?: 'empty' | 'error' | 'search'
}>()

const emit = defineEmits<{
  action: []
}>()
</script>

<template>
  <div class="text-center py-12">
    <!-- Icon -->
    <div class="mx-auto w-16 h-16 mb-4">
      <!-- Empty icon -->
      <svg
        v-if="icon === 'empty' || !icon"
        class="w-full h-full text-gray-400 dark:text-gray-500"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="1.5"
          d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"
        />
      </svg>

      <!-- Error icon -->
      <svg
        v-else-if="icon === 'error'"
        class="w-full h-full text-red-400 dark:text-red-500"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="1.5"
          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
        />
      </svg>

      <!-- Search icon -->
      <svg
        v-else-if="icon === 'search'"
        class="w-full h-full text-gray-400 dark:text-gray-500"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="1.5"
          d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
        />
      </svg>
    </div>

    <!-- Title -->
    <h3 v-if="title" class="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-2">
      {{ title }}
    </h3>

    <!-- Message -->
    <p class="text-gray-500 dark:text-gray-400">
      {{ message }}
    </p>

    <!-- Action button -->
    <button
      v-if="actionLabel"
      @click="emit('action')"
      class="mt-4 text-primary hover:text-primary-dark dark:hover:text-primary-light underline font-medium"
    >
      {{ actionLabel }}
    </button>
  </div>
</template>
