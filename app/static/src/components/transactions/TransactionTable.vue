<script setup lang="ts">
import { ref } from "vue";
import type { Transaction } from "@/types";
import { useLocale } from "@/composables/useLocale";
import { useTransactionsStore } from "@/stores/transactions";
import { useToast } from "@/composables/useToast";

defineProps<{
  transactions: Transaction[];
}>();

const { formatCurrency, formatDate } = useLocale();
const transactionsStore = useTransactionsStore();
const toast = useToast();

const CATEGORIES = [
  "Coffee",
  "Utilities",
  "Insurance",
  "Groceries",
  "Transit",
  "Subscriptions",
  "Travel",
  "Fees",
  "Shopping",
  "Restaurants",
  "Other",
];

const editingId = ref<number | null>(null);

function startEditing(transactionId: number) {
  editingId.value = transactionId;
}

async function handleCategoryChange(transactionId: number, newCategory: string) {
  editingId.value = null;
  try {
    await transactionsStore.updateCategory(
      transactionId,
      newCategory || null
    );
    toast.success("Category updated");
  } catch {
    toast.error("Failed to update category");
  }
}

function cancelEditing() {
  editingId.value = null;
}
</script>

<template>
  <div class="overflow-x-auto max-h-96 overflow-y-auto">
    <table class="w-full">
      <thead class="sr-only">
        <tr>
          <th>Transaction Details</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-gray-100 dark:divide-slate-700">
        <tr
          v-for="transaction in transactions"
          :key="transaction.id"
          class="hover:bg-gray-50 dark:hover:bg-slate-700/50 transition-colors"
        >
          <td class="p-4">
            <div class="flex items-center justify-between">
              <div class="flex-1 min-w-0">
                <div class="flex items-center gap-3 mb-1">
                  <span
                    class="text-xs font-semibold text-gray-900 dark:text-gray-100"
                  >
                    #{{ transaction.id }}
                  </span>
                  <span class="text-xs text-gray-500 dark:text-gray-400">
                    {{ formatDate(transaction.date) }}
                  </span>
                  <!-- Inline category editor -->
                  <select
                    v-if="editingId === transaction.id"
                    :value="transaction.category"
                    @change="handleCategoryChange(transaction.id, ($event.target as HTMLSelectElement).value)"
                    @blur="cancelEditing"
                    class="px-2 py-1 text-xs font-medium rounded-full border border-blue-300 dark:border-blue-600 bg-white dark:bg-slate-800 text-blue-700 dark:text-blue-200 focus:ring-2 focus:ring-blue-400 focus:outline-none"
                    autofocus
                  >
                    <option value="">Uncategorized</option>
                    <option
                      v-for="cat in CATEGORIES"
                      :key="cat"
                      :value="cat"
                    >
                      {{ cat }}
                    </option>
                  </select>
                  <!-- Category badge (clickable) -->
                  <button
                    v-else
                    @click="startEditing(transaction.id)"
                    class="px-2 py-1 text-xs font-medium bg-blue-50 dark:bg-blue-900 text-blue-700 dark:text-blue-200 rounded-full hover:bg-blue-100 dark:hover:bg-blue-800 transition-colors cursor-pointer"
                    title="Click to change category"
                  >
                    {{ transaction.category || "Uncategorized" }}
                  </button>
                </div>
                <div
                  class="text-sm text-gray-900 dark:text-gray-100 font-medium truncate"
                >
                  {{ transaction.description }}
                </div>
              </div>
              <div class="ml-4 text-right">
                <div class="text-lg font-bold text-gray-900 dark:text-gray-100">
                  {{ formatCurrency(transaction.amount) }}
                </div>
              </div>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
