<template>
  <div :class="['chat-bubble', `bubble-${role}`]">
    <div v-if="role === 'assistant'" class="flex gap-3">
      <div class="flex-shrink-0">
        <div
          class="w-8 h-8 rounded-full bg-amber-100 dark:bg-amber-900 flex items-center justify-center"
        >
          <svg
            class="w-5 h-5 text-amber-600 dark:text-amber-400"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path
              d="M10.5 1.5H3.75A2.25 2.25 0 001.5 3.75v12.5A2.25 2.25 0 003.75 18.5h12.5a2.25 2.25 0 002.25-2.25V9.5m-15-4h14m-14 4v10m0-10l4-4m0 4l-4 4"
              stroke="currentColor"
              stroke-width="1.5"
              fill="none"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </div>
      </div>
      <div class="flex-1">
        <MarkdownRenderer :content="content" />
        <div
          class="flex items-center gap-2 mt-2 text-xs text-gray-500 dark:text-gray-400"
        >
          <span>{{ formattedTime }}</span>
          <button
            @click="copyToClipboard"
            class="hover:text-gray-700 dark:hover:text-gray-200 transition-colors"
            title="Copy message"
          >
            <svg
              class="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
    <div v-else class="ml-auto max-w-xs lg:max-w-sm">
      <div class="bg-blue-600 dark:bg-blue-700 text-white rounded-lg px-4 py-2">
        <p class="text-sm whitespace-pre-wrap break-words">{{ content }}</p>
      </div>
      <div
        class="flex justify-end mt-1 text-xs text-gray-500 dark:text-gray-400"
      >
        {{ formattedTime }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import MarkdownRenderer from "./MarkdownRenderer.vue";
import { useToast } from "../../composables/useToast";

interface Props {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

const props = defineProps<Props>();
const { showToast } = useToast();

const formattedTime = computed(() => {
  const now = new Date();
  const msgTime = new Date(props.timestamp);
  const diff = now.getTime() - msgTime.getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(diff / 86400000);

  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  if (hours < 24) return `${hours}h ago`;
  if (days < 7) return `${days}d ago`;

  return msgTime.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
});

const copyToClipboard = async () => {
  try {
    await navigator.clipboard.writeText(props.content);
    showToast("Message copied to clipboard", "success");
  } catch {
    showToast("Failed to copy message", "error");
  }
};
</script>

<style scoped>
.chat-bubble {
  display: flex;
  margin-bottom: 1rem;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.bubble-user {
  justify-content: flex-end;
}

.bubble-assistant {
  justify-content: flex-start;
}
</style>
