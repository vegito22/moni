<script setup lang="ts">
import { ref, nextTick, watch, computed } from "vue";
import { useChat } from "@/composables/useChat";
import { useToast } from "@/composables/useToast";
import BaseCard from "@/components/shared/BaseCard.vue";
import MarkdownRenderer from "@/components/assistant/MarkdownRenderer.vue";

const messagesContainer = ref<HTMLElement | null>(null);
const inputRef = ref<HTMLTextAreaElement | null>(null);

const { messages, input, isLoading, handleSubmit, clearMessages, stop } =
  useChat({
    api: "/api/v1/assistant/stream",
    onFinish: () => {
      nextTick(() => {
        scrollToBottom();
        inputRef.value?.focus();
      });
    },
    onError: (error) => {
      console.error("Chat error:", error);
      showToast("Failed to get response. Please try again.", "error");
    },
  });

const { showToast } = useToast();

const suggestions = [
  { icon: "📊", text: "What are my top spending categories?" },
  { icon: "💰", text: "How much did I spend this month?" },
  { icon: "📈", text: "Compare my spending to last month" },
  { icon: "💡", text: "Give me tips to save money" },
];

const hasMessages = computed(() => messages.value.length > 0);

// Watch for message changes and scroll
watch(
  () => messages.value.length,
  () => nextTick(scrollToBottom)
);

watch(
  () => messages.value[messages.value.length - 1]?.content,
  () => nextTick(scrollToBottom)
);

async function sendMessage(messageText?: string) {
  const text = messageText || input.value.trim();
  if (!text || isLoading.value) return;
  await handleSubmit(undefined, text);
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTo({
      top: messagesContainer.value.scrollHeight,
      behavior: "smooth",
    });
  }
}

function handleKeyDown(event: KeyboardEvent) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
}

function handleClear() {
  clearMessages();
  showToast("Chat cleared", "success");
}

function copyMessage(content: string) {
  navigator.clipboard.writeText(content);
  showToast("Copied to clipboard", "success");
}

function formatTime(date: Date) {
  return new Date(date).toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
  });
}

// Auto-resize textarea
function autoResize(event: Event) {
  const textarea = event.target as HTMLTextAreaElement;
  textarea.style.height = "auto";
  textarea.style.height = Math.min(textarea.scrollHeight, 200) + "px";
}
</script>

<template>
  <div class="chat-page">
    <!-- Header Card (Full Width) -->
    <BaseCard
      gradient
      gradient-from="#f59e0b"
      gradient-to="#d97706"
      class="chat-header"
    >
      <h1 class="text-2xl font-bold mb-1">AI Assistant</h1>
      <p class="opacity-90 text-sm">
        Ask questions about your finances and get AI-powered insights.
      </p>
    </BaseCard>

    <!-- Chat Container (Centered) -->
    <div class="chat-container">
      <!-- Messages Area -->
      <div ref="messagesContainer" class="chat-messages">
        <!-- Empty State -->
        <div v-if="!hasMessages" class="empty-state">
          <div class="empty-icon">
            <svg
              class="w-12 h-12 text-amber-500"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.5"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z"
              />
            </svg>
          </div>
          <h2 class="empty-title">How can I help you today?</h2>
          <p class="empty-subtitle">Ask me anything about your finances</p>

          <div class="suggestions-grid">
            <button
              v-for="suggestion in suggestions"
              :key="suggestion.text"
              @click="sendMessage(suggestion.text)"
              class="suggestion-card"
            >
              <span class="suggestion-icon">{{ suggestion.icon }}</span>
              <span class="suggestion-text">{{ suggestion.text }}</span>
            </button>
          </div>
        </div>

        <!-- Messages -->
        <div v-else class="messages-list">
          <div
            v-for="message in messages"
            :key="message.id"
            :class="['message', message.role]"
          >
            <!-- User Message (Right aligned) -->
            <template v-if="message.role === 'user'">
              <div class="user-message-wrapper">
                <div class="user-bubble">
                  <p class="user-message-text">{{ message.content }}</p>
                </div>
                <span class="message-time">{{
                  formatTime(message.timestamp)
                }}</span>
              </div>
            </template>

            <!-- Assistant Message (Left aligned) -->
            <template v-else>
              <div class="assistant-message-wrapper">
                <div class="avatar assistant-avatar">
                  <svg
                    class="w-5 h-5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z"
                    />
                  </svg>
                </div>
                <div class="assistant-content">
                  <div class="assistant-bubble">
                    <MarkdownRenderer
                      v-if="message.content"
                      :content="message.content"
                    />
                    <div v-else-if="isLoading" class="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                  <div class="assistant-footer">
                    <span class="message-time">{{
                      formatTime(message.timestamp)
                    }}</span>
                    <button
                      v-if="message.content"
                      @click="copyMessage(message.content)"
                      class="action-btn"
                      title="Copy"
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
            </template>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="chat-input-container">
        <div class="chat-input-wrapper">
          <!-- Clear button -->
          <button
            v-if="hasMessages"
            @click="handleClear"
            class="clear-btn"
            title="Clear chat"
          >
            <svg
              class="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
              />
            </svg>
          </button>

          <div class="input-box">
            <textarea
              ref="inputRef"
              v-model="input"
              @keydown="handleKeyDown"
              @input="autoResize"
              placeholder="Message Moni..."
              :disabled="isLoading"
              rows="1"
              class="chat-textarea"
            ></textarea>

            <button
              v-if="isLoading"
              @click="stop"
              class="send-btn stop"
              title="Stop generating"
            >
              <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                <rect x="6" y="6" width="12" height="12" rx="2" />
              </svg>
            </button>
            <button
              v-else
              @click="sendMessage()"
              :disabled="!input.trim()"
              class="send-btn"
              title="Send message"
            >
              <svg
                class="w-5 h-5"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5"
                />
              </svg>
            </button>
          </div>
        </div>
        <p class="input-hint">
          Moni can help with spending insights, budgeting tips, and transaction
          lookups
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 5rem);
}

@media (min-width: 1024px) {
  .chat-page {
    height: calc(100vh - 6rem);
  }
}

.chat-header {
  flex-shrink: 0;
  margin-bottom: 1rem;
}

.chat-container {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 1rem;
  overflow: hidden;
}

.dark .chat-container {
  background: #1e293b;
  border: 1px solid #475569;
  box-shadow: 0 0 0 1px rgba(71, 85, 105, 0.5), 0 4px 20px rgba(0, 0, 0, 0.3);
}

/* Messages Area */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
  min-height: 0;
  /* Override global styles */
  border: none !important;
  background: transparent !important;
  max-height: none !important;
  border-radius: 0 !important;
}

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  padding: 1.5rem;
}

.empty-icon {
  margin-bottom: 1.5rem;
}

.empty-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: var(--text-primary, #1e293b);
  margin-bottom: 0.5rem;
}

.dark .empty-title {
  color: #f1f5f9;
}

.empty-subtitle {
  font-size: 1rem;
  color: var(--text-secondary, #64748b);
  margin-bottom: 2rem;
}

.dark .empty-subtitle {
  color: #94a3b8;
}

.suggestions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
  max-width: 600px;
  width: 100%;
}

@media (max-width: 640px) {
  .suggestions-grid {
    grid-template-columns: 1fr;
  }
}

.suggestion-card {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 1rem;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  text-align: left;
  cursor: pointer;
  transition: all 0.2s;
}

.dark .suggestion-card {
  background: #1e293b;
  border-color: #334155;
}

.suggestion-card:hover {
  border-color: #f59e0b;
  background: #fffbeb;
}

.dark .suggestion-card:hover {
  border-color: #f59e0b;
  background: #292524;
}

.suggestion-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.suggestion-text {
  font-size: 0.875rem;
  color: #374151;
  line-height: 1.4;
}

.dark .suggestion-text {
  color: #d1d5db;
}

/* Messages List */
.messages-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.message {
  display: flex;
}

/* User Message - Right aligned */
.user-message-wrapper {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  margin-left: auto;
  max-width: 80%;
}

.user-bubble {
  background: #3b82f6;
  color: white;
  padding: 0.75rem 1rem;
  border-radius: 1.25rem 1.25rem 0.25rem 1.25rem;
  font-size: 0.9375rem;
  line-height: 1.5;
}

.user-message-text {
  white-space: pre-wrap;
  margin: 0;
}

/* Assistant Message - Left aligned */
.assistant-message-wrapper {
  display: flex;
  gap: 0.75rem;
  max-width: 85%;
}

.avatar {
  width: 2rem;
  height: 2rem;
  border-radius: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.assistant-avatar {
  background: #f59e0b;
  color: white;
}

.assistant-content {
  flex: 1;
  min-width: 0;
}

.assistant-bubble {
  background: #f1f5f9;
  padding: 0.75rem 1rem;
  border-radius: 1.25rem 1.25rem 1.25rem 0.25rem;
  font-size: 0.9375rem;
  line-height: 1.6;
  color: #1e293b;
}

.dark .assistant-bubble {
  background: #334155;
  color: #f1f5f9;
}

.assistant-footer {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.25rem;
  padding-left: 0.25rem;
}

.message-time {
  font-size: 0.75rem;
  color: #94a3b8;
}

.user-message-wrapper .message-time {
  margin-top: 0.25rem;
  margin-right: 0.25rem;
}

/* Typing Indicator */
.typing-indicator {
  display: flex;
  gap: 0.25rem;
  padding: 0.5rem 0;
}

.typing-indicator span {
  width: 0.5rem;
  height: 0.5rem;
  background: #94a3b8;
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-4px);
    opacity: 1;
  }
}

/* Message Actions */
.message-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
  opacity: 0;
  transition: opacity 0.2s;
}

.message:hover .message-actions {
  opacity: 1;
}

.action-btn {
  padding: 0.375rem;
  color: #64748b;
  border-radius: 0.375rem;
  transition: all 0.15s;
}

.action-btn:hover {
  background: #f1f5f9;
  color: #1e293b;
}

.dark .action-btn:hover {
  background: #334155;
  color: #f1f5f9;
}

/* Input Area */
.chat-input-container {
  padding: 1rem 1.5rem 1.5rem;
  flex-shrink: 0;
  border-top: 1px solid #e2e8f0;
}

.dark .chat-input-container {
  border-top-color: #334155;
}

.dark .chat-input-container {
  /* inherits styles */
}

.chat-input-wrapper {
  display: flex;
  align-items: flex-end;
  gap: 0.75rem;
}

.clear-btn {
  padding: 0.625rem;
  color: #64748b;
  border-radius: 0.5rem;
  transition: all 0.15s;
  flex-shrink: 0;
}

.clear-btn:hover {
  background: #fee2e2;
  color: #dc2626;
}

.dark .clear-btn:hover {
  background: #450a0a;
  color: #fca5a5;
}

.input-box {
  flex: 1;
  display: flex;
  align-items: flex-end;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 1rem;
  transition: all 0.2s;
}

.dark .input-box {
  background: #1e293b;
  border-color: #334155;
}

.input-box:focus-within {
  border-color: #f59e0b;
  box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.1);
}

.chat-textarea {
  flex: 1;
  resize: none;
  border: none;
  background: transparent;
  font-size: 0.9375rem;
  line-height: 1.5;
  color: #1e293b;
  max-height: 200px;
}

.dark .chat-textarea {
  color: #f1f5f9;
}

.chat-textarea::placeholder {
  color: #94a3b8;
}

.chat-textarea:focus {
  outline: none;
}

.send-btn {
  flex-shrink: 0;
  padding: 0.5rem;
  background: #f59e0b;
  color: white;
  border-radius: 0.5rem;
  transition: all 0.15s;
}

.send-btn:hover:not(:disabled) {
  background: #d97706;
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.send-btn.stop {
  background: #ef4444;
}

.send-btn.stop:hover {
  background: #dc2626;
}

.input-hint {
  font-size: 0.75rem;
  color: #94a3b8;
  text-align: center;
  margin-top: 0.75rem;
}
</style>
