<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import BaseCard from "@/components/shared/BaseCard.vue";
import StatCard from "@/components/shared/StatCard.vue";
import MonthlyExpensesChart from "@/components/dashboard/MonthlyExpensesChart.vue";
import CategoryBreakdownChart from "@/components/dashboard/CategoryBreakdownChart.vue";
import { useAnalyticsStore } from "@/stores/analytics";
import { useLocale } from "@/composables/useLocale";

const router = useRouter();
const analyticsStore = useAnalyticsStore();
const { formatCurrency } = useLocale();

// Income visibility (hidden by default)
const showIncome = ref(false);

const formattedIncome = computed(() => {
  if (!showIncome.value) return "******";
  return formatCurrency(analyticsStore.monthlyIncome ?? 0);
});

const formattedTotalExpense = computed(() => {
  return formatCurrency(analyticsStore.totalExpense);
});

const formattedLastMonthExpense = computed(() => {
  return formatCurrency(analyticsStore.lastMonthExpense);
});

const lastMonthLabel = computed(() => {
  const now = new Date();
  const lastMonth = new Date(now.getFullYear(), now.getMonth() - 1, 1);
  return lastMonth.toLocaleString("default", { month: "short", year: "numeric" });
});

// Calculate savings/deficit compared to income as percentage
const incomeVsExpense = computed(() => {
  const income = analyticsStore.monthlyIncome;
  const avgExpense = analyticsStore.avgMonthlyExpenses;
  if (!income || !avgExpense) return null;

  const pct = ((income - avgExpense) / income) * 100;
  return {
    text: `${Math.abs(pct).toFixed(0)}%`,
    type: pct >= 0 ? 'positive' : 'negative' as 'positive' | 'negative'
  };
});

function navigateToMonth(month: string) {
  router.push(`/transactions?month=${month}`);
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header Card -->
    <BaseCard gradient gradient-from="#2563eb" gradient-to="#1e40af">
      <h1 class="text-2xl font-bold mb-2">Welcome to Moni</h1>
      <p class="opacity-90">
        Track your expenses, manage assets, and get AI-powered insights.
      </p>
    </BaseCard>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div
        class="bg-white dark:bg-slate-800 rounded-xl p-6 border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow cursor-pointer"
        @click="showIncome = !showIncome"
      >
        <p class="text-sm font-medium text-gray-500 dark:text-gray-400">
          {{ showIncome ? "Monthly Income" : "Click to view" }}
        </p>
        <p class="mt-2 text-3xl font-bold text-gray-900 dark:text-gray-100">
          {{ formattedIncome }}
        </p>
        <p v-if="!showIncome" class="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Monthly Income
        </p>
      </div>
      <StatCard
        label="Total Expenses"
        :value="formattedTotalExpense"
        subtext="Last 12 months"
      />
      <StatCard
        label="Avg Monthly"
        :value="formatCurrency(analyticsStore.avgMonthlyExpenses)"
        :subtext="incomeVsExpense?.text"
        :subtext-type="incomeVsExpense?.type"
      />
      <StatCard
        :label="lastMonthLabel"
        :value="formattedLastMonthExpense"
        :trend="analyticsStore.lastMonthTrend"
      />
    </div>

    <!-- Section Header -->
    <h2 class="text-xl font-semibold text-gray-900 dark:text-gray-100">
      12 Month Overview
    </h2>

    <!-- Charts Row -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Monthly Overview Chart (2 columns) -->
      <BaseCard class="lg:col-span-2">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
          Monthly Expenses
        </h3>
        <div class="h-80">
          <MonthlyExpensesChart
            :data="analyticsStore.monthlyChartData"
            :loading="analyticsStore.loading"
            @bar-click="navigateToMonth"
          />
        </div>
      </BaseCard>

      <!-- Category Breakdown Chart (1 column) -->
      <BaseCard>
        <h3 class="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
          Category Breakdown
        </h3>
        <div class="h-80">
          <CategoryBreakdownChart
            :data="analyticsStore.categoryChartData"
            :loading="analyticsStore.loading"
          />
        </div>
      </BaseCard>
    </div>

    <!-- Recurring Expenses Section -->
    <div v-if="analyticsStore.subscriptionCount > 0">
      <h2 class="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
        Recurring Expenses
        <span class="text-sm font-normal text-gray-500 dark:text-gray-400 ml-2">
          {{ analyticsStore.subscriptionCount }} detected · {{ formatCurrency(analyticsStore.recurringMonthlyCost) }}/mo
        </span>
      </h2>

      <BaseCard>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="text-left text-sm text-gray-500 dark:text-gray-400 border-b border-gray-200 dark:border-slate-700">
                <th class="pb-3 font-medium">Merchant</th>
                <th class="pb-3 font-medium">Category</th>
                <th class="pb-3 font-medium">Frequency</th>
                <th class="pb-3 font-medium text-right">Amount</th>
                <th class="pb-3 font-medium text-right">Monthly</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in analyticsStore.recurringTransactions"
                :key="item.normalized_name"
                class="border-b border-gray-100 dark:border-slate-700/50 last:border-0"
              >
                <td class="py-3">
                  <div class="font-medium text-gray-900 dark:text-gray-100">
                    {{ item.merchant }}
                  </div>
                  <div class="text-xs text-gray-500 dark:text-gray-400">
                    Next: {{ item.next_expected_date }}
                  </div>
                </td>
                <td class="py-3">
                  <span class="px-2 py-1 text-xs font-medium bg-gray-100 dark:bg-slate-700 text-gray-700 dark:text-gray-300 rounded-full">
                    {{ item.category }}
                  </span>
                </td>
                <td class="py-3 text-gray-600 dark:text-gray-300 capitalize">
                  {{ item.frequency }}
                </td>
                <td class="py-3 text-right font-medium text-gray-900 dark:text-gray-100">
                  {{ formatCurrency(item.average_amount) }}
                </td>
                <td class="py-3 text-right text-gray-600 dark:text-gray-300">
                  {{ formatCurrency(item.estimated_monthly_cost) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </BaseCard>
    </div>
  </div>
</template>
