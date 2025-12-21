<template>
  <button @click="handleClick" class="quick-query-chip">
    <span class="chip-icon">{{ icon }}</span>
    <span class="chip-text">{{ query }}</span>
  </button>
</template>

<script setup lang="ts">
interface Props {
  query: string;
  icon: string;
}

const props = defineProps<Props>();
const emit = defineEmits<{
  select: [query: string];
}>();

function handleClick() {
  emit('select', props.query);
}
</script>

<style scoped>
.quick-query-chip {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  width: 100%;
  padding: 0.875rem;
  background-color: white;
  border: 1.5px solid #e5e7eb;
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: left;
}

.quick-query-chip:hover {
  border-color: #f59e0b;
  background-color: #fffbf0;
  box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.1);
}

.dark .quick-query-chip {
  background-color: #1f2937;
  border-color: #374151;
}

.dark .quick-query-chip:hover {
  border-color: #f59e0b;
  background-color: #292e38;
}

.chip-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.chip-text {
  flex: 1;
  font-size: 0.875rem;
  color: #374151;
  line-height: 1.5;
  word-break: break-word;
}

.dark .chip-text {
  color: #d1d5db;
}
</style>
