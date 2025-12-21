<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import BaseCard from '@/components/shared/BaseCard.vue'
import FilterBar from '@/components/shared/FilterBar.vue'
import EmptyState from '@/components/shared/EmptyState.vue'
import TransactionTable from '@/components/transactions/TransactionTable.vue'
import UploadStatementModal from '@/components/transactions/UploadStatementModal.vue'
import { useTransactionsStore } from '@/stores/transactions'
import { useFilters } from '@/composables/useFilters'

const route = useRoute()
const transactionsStore = useTransactionsStore()
const { syncFromURL, watchFilters } = useFilters()

// Upload modal state
const showUploadModal = ref(false)

onMounted(async () => {
  await transactionsStore.fetchTransactions()
  syncFromURL()
  watchFilters()
})

// Re-sync from URL when route changes
watch(() => route.query, () => {
  syncFromURL()
})

function handleClearFilters() {
  transactionsStore.clearFilters()
}

async function handleUploadSuccess(count: number) {
  // Refresh transactions after upload
  await transactionsStore.fetchTransactions()
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header Card -->
    <BaseCard gradient gradient-from="#9333ea" gradient-to="#7e22ce">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold mb-2">Transactions</h1>
          <p class="opacity-90">View and filter all your transactions.</p>
        </div>
        <button
          @click="showUploadModal = true"
          class="flex items-center gap-2 px-4 py-2 bg-white/20 hover:bg-white/30 text-white rounded-lg transition-colors"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
          </svg>
          Upload Statement
        </button>
      </div>
    </BaseCard>

    <!-- Upload Statement Modal -->
    <UploadStatementModal
      :open="showUploadModal"
      @close="showUploadModal = false"
      @uploaded="handleUploadSuccess"
    />

    <!-- Filter Bar -->
    <FilterBar
      :search-value="transactionsStore.filters.search"
      :category-value="transactionsStore.filters.category"
      :month-value="transactionsStore.filters.month"
      :categories="transactionsStore.categories"
      @update:search-value="transactionsStore.setFilter('search', $event)"
      @update:category-value="transactionsStore.setFilter('category', $event)"
      @update:month-value="transactionsStore.setFilter('month', $event)"
      @clear="handleClearFilters"
    />

    <!-- Transactions Table Card -->
    <BaseCard :no-padding="true">
      <!-- Filter Active Indicator -->
      <div
        v-if="transactionsStore.hasActiveFilters"
        class="px-6 py-3 bg-blue-50 dark:bg-blue-900/30 border-b border-blue-100 dark:border-blue-800"
      >
        <div class="flex items-center gap-2 text-sm text-blue-700 dark:text-blue-300">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <span>Filters Active:</span>
          <span v-if="transactionsStore.filters.search">Search: "{{ transactionsStore.filters.search }}"</span>
          <span v-if="transactionsStore.filters.category">| Category: {{ transactionsStore.filters.category }}</span>
          <span v-if="transactionsStore.filters.month">| Month: {{ transactionsStore.filters.month }}</span>
        </div>
      </div>

      <!-- Results Count -->
      <div class="px-6 py-3 border-b border-gray-200 dark:border-slate-700 text-sm text-gray-500 dark:text-gray-400">
        Showing {{ transactionsStore.filteredTransactions.length }} of {{ transactionsStore.transactions.length }} transactions
      </div>

      <!-- Loading State -->
      <div v-if="transactionsStore.loading" class="p-8 text-center text-gray-500 dark:text-gray-400">
        Loading transactions...
      </div>

      <!-- Empty State -->
      <EmptyState
        v-else-if="transactionsStore.transactions.length === 0"
        message="No transactions found"
        icon="empty"
      />

      <!-- No Results State -->
      <EmptyState
        v-else-if="transactionsStore.filteredTransactions.length === 0"
        message="No transactions match your filters"
        icon="search"
        action-label="Clear filters"
        @action="handleClearFilters"
      />

      <!-- Transaction Table -->
      <TransactionTable
        v-else
        :transactions="transactionsStore.filteredTransactions"
      />
    </BaseCard>
  </div>
</template>
