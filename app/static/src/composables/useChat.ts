/**
 * useChat composable for streaming chat with the AI assistant.
 *
 * Inspired by Vercel AI SDK's useChat, but adapted for our
 * custom streaming endpoint at /api/v1/assistant/stream
 */

import { ref, type Ref } from "vue";
import type { ChatMessage } from "@/types";

export interface UseChatOptions {
  /** API endpoint for streaming chat */
  api?: string;
  /** Initial messages to populate the chat */
  initialMessages?: ChatMessage[];
  /** Callback when response is complete */
  onFinish?: (message: ChatMessage) => void;
  /** Callback on error */
  onError?: (error: Error) => void;
}

export interface UseChatReturn {
  /** All messages in the conversation */
  messages: Ref<ChatMessage[]>;
  /** Current input value */
  input: Ref<string>;
  /** Whether the assistant is currently responding */
  isLoading: Ref<boolean>;
  /** Any error that occurred */
  error: Ref<Error | null>;
  /** Send a message (uses input value if no message provided) */
  handleSubmit: (e?: Event, message?: string) => Promise<void>;
  /** Append a message without sending to API */
  append: (message: Omit<ChatMessage, "id" | "timestamp">) => void;
  /** Clear all messages */
  clearMessages: () => void;
  /** Stop current response (aborts the stream) */
  stop: () => void;
  /** Set input value */
  setInput: (value: string) => void;
}

export function useChat(options: UseChatOptions = {}): UseChatReturn {
  const {
    api = "/api/v1/assistant/stream",
    initialMessages = [],
    onFinish,
    onError,
  } = options;

  // State
  const messages = ref<ChatMessage[]>([...initialMessages]);
  const input = ref("");
  const isLoading = ref(false);
  const error = ref<Error | null>(null);

  // Abort controller for stopping streams
  let abortController: AbortController | null = null;

  // Generate unique message ID
  const generateId = () => Date.now() + Math.random();

  // Append a message to the chat
  function append(message: Omit<ChatMessage, "id" | "timestamp">) {
    const newMessage: ChatMessage = {
      ...message,
      id: generateId(),
      timestamp: new Date(),
    };
    messages.value.push(newMessage);
    return newMessage;
  }

  // Clear messages
  function clearMessages() {
    messages.value = [];
    error.value = null;
    input.value = "";
  }

  // Stop the current stream
  function stop() {
    if (abortController) {
      abortController.abort();
      abortController = null;
      isLoading.value = false;
    }
  }

  // Set input value
  function setInput(value: string) {
    input.value = value;
  }

  // Send a message
  async function handleSubmit(e?: Event, messageOverride?: string) {
    e?.preventDefault();

    const messageText = messageOverride || input.value.trim();
    if (!messageText || isLoading.value) return;

    // Clear input
    input.value = "";
    error.value = null;

    // Add user message
    append({ role: "user", content: messageText });

    // Create placeholder for assistant response
    const assistantMessage: ChatMessage = {
      id: generateId(),
      role: "assistant",
      content: "",
      timestamp: new Date(),
      isStreaming: true,
    };
    messages.value.push(assistantMessage);

    // Start loading
    isLoading.value = true;
    abortController = new AbortController();

    try {
      const response = await fetch(api, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: messageText,
          user_id: "default",
        }),
        signal: abortController.signal,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      if (!response.body) {
        throw new Error("Response body is null");
      }

      // Read the stream
      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        // Decode the chunk and append to message
        const chunk = decoder.decode(value, { stream: true });

        // Update the assistant message content
        const lastMessage = messages.value[messages.value.length - 1];
        if (lastMessage && lastMessage.role === "assistant") {
          lastMessage.content += chunk;
          lastMessage.isStreaming = true;
        }
      }

      // Call onFinish callback
      const finalMessage = messages.value[messages.value.length - 1];
      if (finalMessage && finalMessage.role === "assistant") {
        finalMessage.isStreaming = false;
      }
      if (onFinish && finalMessage) {
        onFinish(finalMessage);
      }
    } catch (err) {
      // Handle abort
      if (err instanceof Error && err.name === "AbortError") {
        return;
      }

      // Handle other errors
      const errorInstance = err instanceof Error ? err : new Error(String(err));
      error.value = errorInstance;

      // Update assistant message with error
      const lastMessage = messages.value[messages.value.length - 1];
      if (lastMessage && lastMessage.role === "assistant") {
        lastMessage.content =
          "I apologize, but I encountered an error. Please try again.";
        lastMessage.isError = true;
        lastMessage.isStreaming = false;
      }

      if (onError) {
        onError(errorInstance);
      }
    } finally {
      isLoading.value = false;
      abortController = null;
    }
  }

  return {
    messages,
    input,
    isLoading,
    error,
    handleSubmit,
    append,
    clearMessages,
    stop,
    setInput,
  };
}
