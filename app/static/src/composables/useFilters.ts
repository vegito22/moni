import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTransactionsStore } from '@/stores/transactions'

export function useFilters() {
  const route = useRoute()
  const router = useRouter()
  const transactionsStore = useTransactionsStore()

  // Sync filters from URL on mount
  function syncFromURL() {
    const params = new URLSearchParams(window.location.search)
    transactionsStore.setFiltersFromURL(params)
  }

  // Update URL when filters change
  function updateURL() {
    const params = new URLSearchParams()

    if (transactionsStore.filters.search) {
      params.set('search', transactionsStore.filters.search)
    }
    if (transactionsStore.filters.category) {
      params.set('category', transactionsStore.filters.category)
    }
    if (transactionsStore.filters.month) {
      params.set('month', transactionsStore.filters.month)
    }

    const query = params.toString()
    const newURL = query ? `${route.path}?${query}` : route.path

    router.replace(newURL)
  }

  // Watch for filter changes and update URL
  function watchFilters() {
    watch(
      () => transactionsStore.filters,
      () => {
        if (route.name === 'transactions') {
          updateURL()
        }
      },
      { deep: true }
    )
  }

  // Navigate to transactions with specific filters
  function navigateWithFilters(month?: string, category?: string) {
    const params = new URLSearchParams()
    if (month) params.set('month', month)
    if (category) params.set('category', category)

    const query = params.toString()
    router.push(`/transactions${query ? `?${query}` : ''}`)
  }

  return {
    syncFromURL,
    updateURL,
    watchFilters,
    navigateWithFilters
  }
}
