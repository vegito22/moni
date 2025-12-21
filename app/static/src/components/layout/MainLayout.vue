<script setup lang="ts">
import { RouterLink } from 'vue-router'
import AppSidebar from './AppSidebar.vue'
import MobileMenu from './MobileMenu.vue'
import ToastContainer from '../shared/ToastContainer.vue'
import { useProfileStore } from '@/stores/profile'

const profileStore = useProfileStore()
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-slate-100 dark:bg-slate-900">
    <!-- Desktop Sidebar -->
    <div class="hidden md:block">
      <AppSidebar />
    </div>

    <!-- Mobile Menu -->
    <MobileMenu />

    <!-- Main Content -->
    <main class="flex-1 overflow-y-auto">
      <!-- AI Not Configured Banner -->
      <div
        v-if="!profileStore.isAIConfigured"
        class="bg-amber-50 dark:bg-amber-900/20 border-b border-amber-200 dark:border-amber-800 px-4 py-3"
      >
        <div class="flex items-center gap-3 max-w-7xl mx-auto">
          <svg
            class="w-5 h-5 text-amber-600 dark:text-amber-400 flex-shrink-0"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
          <p class="text-sm text-amber-800 dark:text-amber-200">
            <span class="font-medium">AI features disabled.</span>
            Transaction categorization and Assistant require an AI provider.
            <RouterLink
              to="/profile"
              class="underline hover:text-amber-900 dark:hover:text-amber-100 font-medium"
            >
              Configure in Settings
            </RouterLink>
          </p>
        </div>
      </div>

      <div class="p-6 lg:p-8">
        <slot />
      </div>
    </main>

    <!-- Toast Container -->
    <ToastContainer />
  </div>
</template>
