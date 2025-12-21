<template>
  <div class="empty-state">
    <div class="empty-state-content">
      <div class="mb-6">
        <svg class="w-20 h-20 mx-auto text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
        </svg>
      </div>
      <h2 class="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">Start a Conversation</h2>
      <p class="text-gray-600 dark:text-gray-400 mb-8 text-center max-w-sm mx-auto">Ask me about your spending, categories, or get personalized financial insights.</p>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
        <QuickQueryChip
          query="What are my top spending categories?"
          icon="📊"
          @select="handleSelect"
        />
        <QuickQueryChip
          query="How much did I spend this month?"
          icon="💰"
          @select="handleSelect"
        />
        <QuickQueryChip
          query="Compare my spending month-over-month"
          icon="📈"
          @select="handleSelect"
        />
        <QuickQueryChip
          query="What are your recommendations for me?"
          icon="💡"
          @select="handleSelect"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import QuickQueryChip from "./QuickQueryChip.vue";

const emit = defineEmits<{
  select: [query: string];
}>();

function handleSelect(query: string) {
  emit('select', query);
}
</script>

<style scoped>
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 300px);
  padding: 2rem;
}

.empty-state-content {
  width: 100%;
  max-width: 500px;
  text-align: center;
}
</style>
