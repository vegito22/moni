import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import type { Transaction, FilterState } from '@/types'
import { api } from '@/services/api'

export const useTransactionsStore = defineStore('transactions', () => {
  // State
  const transactions = ref<Transaction[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const filters = ref<FilterState>({
    search: '',
    category: '',
    month: ''
  })

  // Getters
  const categories = computed(() => {
    const cats = new Set(transactions.value.map(t => t.category))
    return Array.from(cats).sort()
  })

  const filteredTransactions = computed(() => {
    let result = [...transactions.value]

    // Search filter (fuzzy on description)
    if (filters.value.search) {
      const search = filters.value.search.toLowerCase()
      result = result.filter(t =>
        fuzzyMatch(t.description.toLowerCase(), search)
      )
    }

    // Category filter
    if (filters.value.category) {
      result = result.filter(t => t.category === filters.value.category)
    }

    // Month filter (format: YYYY-MM)
    if (filters.value.month) {
      result = result.filter(t => {
        const transactionDate = new Date(t.date)
        const transactionMonth = `${transactionDate.getFullYear()}-${String(transactionDate.getMonth() + 1).padStart(2, '0')}`
        return transactionMonth === filters.value.month
      })
    }

    return result
  })

  const hasActiveFilters = computed(() => {
    return !!(filters.value.search || filters.value.category || filters.value.month)
  })

  // Fuzzy match helper
  function fuzzyMatch(text: string, search: string): boolean {
    if (!search) return true
    if (text.includes(search)) return true

    // Check if all characters appear in order
    let searchIndex = 0
    for (let i = 0; i < text.length && searchIndex < search.length; i++) {
      if (text[i] === search[searchIndex]) {
        searchIndex++
      }
    }
    return searchIndex === search.length
  }

  // Actions
  async function fetchTransactions() {
    if (transactions.value.length > 0) return // Already loaded

    loading.value = true
    error.value = null

    try {
      const data = await api.getTransactions()
      transactions.value = data.map(t => ({
        ...t,
        date: new Date(t.date).toISOString().split('T')[0],
        amount: Number(t.amount.toFixed(2))
      }))
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch transactions'
      console.error('Error fetching transactions:', e)
    } finally {
      loading.value = false
    }
  }

  async function updateCategory(transactionId: number, category: string | null) {
    try {
      const updated = await api.updateTransactionCategory(transactionId, category)
      const index = transactions.value.findIndex(t => t.id === transactionId)
      if (index !== -1) {
        transactions.value[index].category = updated.category || ''
      }
    } catch (e) {
      console.error('Error updating transaction category:', e)
      throw e
    }
  }

  function setFilter(key: keyof FilterState, value: string) {
    filters.value[key] = value
  }

  function clearFilters() {
    filters.value = { search: '', category: '', month: '' }
  }

  function setFiltersFromURL(params: URLSearchParams) {
    filters.value.search = params.get('search') || ''
    filters.value.category = params.get('category') || ''
    filters.value.month = params.get('month') || ''
  }

  return {
    // State
    transactions,
    loading,
    error,
    filters,

    // Getters
    categories,
    filteredTransactions,
    hasActiveFilters,

    // Actions
    fetchTransactions,
    updateCategory,
    setFilter,
    clearFilters,
    setFiltersFromURL
  }
})
