import { ref, computed } from "vue";
import { defineStore } from "pinia";
import type { AnalyticsData, RecurringTransactionsData } from "@/types";
import { api } from "@/services/api";

export const useAnalyticsStore = defineStore("analytics", () => {
  // State
  const data = ref<AnalyticsData | null>(null);
  const recurringData = ref<RecurringTransactionsData | null>(null);
  const loading = ref(true);
  const error = ref<string | null>(null);

  // Getters
  const totalTransactions = computed(() => data.value?.total_transactions ?? 0);
  const totalExpense = computed(() => data.value?.total_expense ?? 0);
  const lastMonthExpense = computed(() => data.value?.last_month_expense ?? 0);
  const lastMonthTrend = computed(() => data.value?.last_month_trend ?? 0);
  const avgMonthlyExpenses = computed(
    () => data.value?.avg_monthly_expenses ?? 0
  );
  const avgLast3MonthExpenses = computed(
    () => data.value?.avg_last_3_month_expenses ?? 0
  );

  const trend = computed(() => {
    if (!data.value || data.value.avg_monthly_expenses === 0) return 0;
    const threeMonth = data.value.avg_last_3_month_expenses;
    const twelveMonth = data.value.avg_monthly_expenses;
    return ((threeMonth - twelveMonth) / twelveMonth) * 100;
  });

  const monthlyBudget = computed(() => data.value?.monthly_budget ?? null);
  const monthlyIncome = computed(() => data.value?.monthly_income ?? null);
  const fixedMonthlyExpenses = computed(() => data.value?.fixed_monthly_expenses ?? null);

  const monthlyTotalsByCategory = computed(
    () => data.value?.monthly_totals_by_category ?? {}
  );
  const categoryBreakdown = computed(
    () => data.value?.category_breakdown ?? {}
  );

  const isLoaded = computed(() => data.value !== null);

  // Helper to format "YYYY-MM" to month name
  function formatMonthLabel(yearMonth: string): string {
    const [year, month] = yearMonth.split("-");
    const date = new Date(parseInt(year), parseInt(month) - 1, 1);
    return date.toLocaleString("default", { month: "short" });
  }

  // Chart data getters
  const monthlyChartData = computed(() => {
    if (!data.value?.monthly_totals_by_category)
      return { labels: [], datasets: [], monthlyBudget: null, monthlyIncome: null };

    const monthlyData = data.value.monthly_totals_by_category;
    const months = Object.keys(monthlyData).sort();
    const monthLabels = months.map(formatMonthLabel);

    // Get all unique categories
    const allCategories = new Set<string>();
    Object.values(monthlyData).forEach((monthData) => {
      Object.keys(monthData).forEach((cat) => allCategories.add(cat));
    });
    const categories = Array.from(allCategories).sort();

    // Color palette for expense categories
    const colors = [
      "#2563eb",
      "#7c3aed",
      "#db2777",
      "#dc2626",
      "#ea580c",
      "#d97706",
      "#65a30d",
      "#059669",
      "#0891b2",
      "#4f46e5",
      "#9333ea",
      "#be185d",
      "#b91c1c",
      "#c2410c",
      "#a16207",
    ];

    const datasets: any[] = categories.map((category, index) => ({
      type: "bar",
      label: category,
      data: months.map((month) => monthlyData[month]?.[category] || 0),
      backgroundColor: colors[index % colors.length],
      borderColor: colors[index % colors.length],
      borderWidth: 1,
      stack: "expenses",
    }));

    // Add budget line if available
    if (data.value.monthly_budget) {
      datasets.push({
        type: "line",
        label: "Budget",
        data: months.map(() => data.value!.monthly_budget),
        borderColor: "#f59e0b",
        backgroundColor: "transparent",
        borderWidth: 2,
        borderDash: [5, 5],
        pointRadius: 0,
        pointHoverRadius: 4,
        fill: false,
        stack: "budget",
      });
    }

    return {
      labels: monthLabels,
      rawLabels: months, // Keep YYYY-MM format for click navigation
      datasets,
      monthlyBudget: data.value.monthly_budget
    };
  });

  const categoryChartData = computed(() => {
    if (!data.value?.category_breakdown) return { labels: [], data: [] };

    const labels = Object.keys(data.value.category_breakdown);
    const chartData = Object.values(data.value.category_breakdown);

    return { labels, data: chartData };
  });

  // Actions
  async function fetchAnalytics() {
    if (data.value) return; // Already loaded

    loading.value = true;
    error.value = null;

    try {
      const [analyticsData, recurring] = await Promise.all([
        api.getAnalytics(),
        api.getRecurringTransactions(),
      ]);
      data.value = analyticsData;
      recurringData.value = recurring;
    } catch (e) {
      error.value =
        e instanceof Error ? e.message : "Failed to fetch analytics";
      console.error("Error fetching analytics:", e);
    } finally {
      loading.value = false;
    }
  }

  function refresh() {
    data.value = null;
    recurringData.value = null;
    return fetchAnalytics();
  }

  // Recurring transactions getters
  const recurringTransactions = computed(
    () => recurringData.value?.recurring_transactions ?? []
  );
  const recurringMonthlyCost = computed(
    () => recurringData.value?.summary.total_monthly_cost ?? 0
  );
  const recurringAnnualCost = computed(
    () => recurringData.value?.summary.total_annual_cost ?? 0
  );
  const subscriptionCount = computed(
    () => recurringData.value?.summary.subscription_count ?? 0
  );

  return {
    // State
    data,
    recurringData,
    loading,
    error,

    // Getters
    totalTransactions,
    totalExpense,
    lastMonthExpense,
    lastMonthTrend,
    avgMonthlyExpenses,
    avgLast3MonthExpenses,
    trend,
    monthlyBudget,
    monthlyIncome,
    fixedMonthlyExpenses,
    monthlyTotalsByCategory,
    categoryBreakdown,
    isLoaded,
    monthlyChartData,
    categoryChartData,

    // Recurring getters
    recurringTransactions,
    recurringMonthlyCost,
    recurringAnnualCost,
    subscriptionCount,

    // Actions
    fetchAnalytics,
    refresh,
  };
});
