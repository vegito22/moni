<script setup lang="ts">
import { Dialog, DialogPanel, TransitionRoot, TransitionChild } from '@headlessui/vue'
import NavItem from './NavItem.vue'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()
</script>

<template>
  <!-- Mobile FAB -->
  <button
    v-if="!appStore.sidebarOpen"
    @click="appStore.toggleSidebar()"
    class="md:hidden fixed bottom-6 right-6 z-40 w-14 h-14 rounded-full bg-primary text-white shadow-lg flex items-center justify-center hover:bg-primary-dark transition-colors"
  >
    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
    </svg>
  </button>

  <!-- Mobile Sidebar -->
  <TransitionRoot :show="appStore.sidebarOpen" as="template">
    <Dialog @close="appStore.closeSidebar()" class="relative z-50 md:hidden">
      <!-- Backdrop -->
      <TransitionChild
        as="template"
        enter="ease-out duration-300"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="ease-in duration-200"
        leave-from="opacity-100"
        leave-to="opacity-0"
      >
        <div class="fixed inset-0 bg-black/50" />
      </TransitionChild>

      <!-- Sidebar Panel -->
      <div class="fixed inset-0">
        <TransitionChild
          as="template"
          enter="ease-out duration-300"
          enter-from="-translate-x-full"
          enter-to="translate-x-0"
          leave="ease-in duration-200"
          leave-from="translate-x-0"
          leave-to="-translate-x-full"
        >
          <DialogPanel class="w-64 h-full bg-white dark:bg-slate-800 shadow-xl">
            <!-- Header -->
            <div class="p-6 border-b border-gray-200 dark:border-slate-700 flex items-center justify-between">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-lg bg-gradient-to-br from-primary to-primary-dark flex items-center justify-center">
                  <span class="text-white font-bold text-lg">M</span>
                </div>
                <div>
                  <h1 class="text-lg font-bold text-gray-900 dark:text-gray-100">Moni</h1>
                  <p class="text-xs text-gray-500 dark:text-gray-400">AI-Powered Finance</p>
                </div>
              </div>
              <button
                @click="appStore.closeSidebar()"
                class="p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <!-- Navigation -->
            <nav class="flex-1 p-4 space-y-1" @click="appStore.closeSidebar()">
              <NavItem to="/" label="Dashboard" icon="home" />
              <NavItem to="/transactions" label="Transactions" icon="transactions" />
              <NavItem to="/assets" label="Assets" icon="assets" />
              <NavItem to="/assistant" label="Assistant" icon="assistant" />
              <NavItem to="/profile" label="Profile" icon="profile" />
            </nav>

            <!-- Footer -->
            <div class="p-4 border-t border-gray-200 dark:border-slate-700">
              <button
                @click="appStore.toggleDarkMode()"
                class="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-700 transition-colors"
              >
                <svg v-if="!appStore.darkMode" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
                </svg>
                <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
                </svg>
                <span>{{ appStore.darkMode ? 'Dark Mode' : 'Light Mode' }}</span>
              </button>
            </div>
          </DialogPanel>
        </TransitionChild>
      </div>
    </Dialog>
  </TransitionRoot>
</template>
