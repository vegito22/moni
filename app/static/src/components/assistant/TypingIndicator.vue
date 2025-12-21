<template>
  <div class="flex items-center gap-1.5">
    <span class="typing-dot"></span>
    <span class="typing-dot" style="animation-delay: 0.15s"></span>
    <span class="typing-dot" style="animation-delay: 0.3s"></span>
  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
@keyframes typing-bounce {
  0%, 100% {
    transform: translateY(0);
    opacity: 0.5;
  }
  50% {
    transform: translateY(-6px);
    opacity: 1;
  }
}

.typing-dot {
  display: inline-block;
  width: 0.5rem;
  height: 0.5rem;
  background-color: #f59e0b;
  border-radius: 50%;
  animation: typing-bounce 1.4s infinite ease-in-out;
}
</style>
