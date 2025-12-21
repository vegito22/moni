<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from "vue";
import { Chart } from "chart.js/auto";
import { useAppStore } from "@/stores/app";
import { useLocale } from "@/composables/useLocale";
import type { AssetCategory } from "@/types";

const props = defineProps<{
  categories: AssetCategory[];
  loading: boolean;
}>();

const appStore = useAppStore();
const { formatCurrency } = useLocale();
const canvasRef = ref<HTMLCanvasElement | null>(null);
let chart: Chart | null = null;

const colors = [
  "#2563eb",
  "#14b8a6",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#6366f1",
  "#8b5cf6",
];

const chartData = computed(() => ({
  labels: props.categories.map((c) => c.name),
  data: props.categories.map((c) => c.totalValue || 0),
}));

function getChartConfig(): any {
  const isDark = appStore.darkMode;

  return {
    type: "doughnut",
    data: {
      labels: chartData.value.labels,
      datasets: [
        {
          data: chartData.value.data,
          backgroundColor: colors.slice(0, chartData.value.labels.length),
          borderWidth: 1,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "60%",
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          backgroundColor: isDark ? "#1e293b" : "#ffffff",
          titleColor: isDark ? "#e2e8f0" : "#1e293b",
          bodyColor: isDark ? "#cbd5e1" : "#475569",
          borderColor: isDark ? "#334155" : "#e2e8f0",
          borderWidth: 1,
          callbacks: {
            label: (context: any) => {
              const value = context.parsed || 0;
              const data = context.dataset?.data || [];
              const total = data.reduce((a: number, b: number) => a + b, 0);
              const percentage =
                total > 0 ? ((value / total) * 100).toFixed(1) : "0";
              return `${context.label}: ${formatCurrency(
                value
              )} (${percentage}%)`;
            },
          },
        },
      },
    },
  };
}

function createChart() {
  if (!canvasRef.value || chartData.value.labels.length === 0) return;

  if (chart) {
    chart.destroy();
    chart = null;
  }

  chart = new Chart(canvasRef.value, getChartConfig());
}

function updateChart() {
  if (!chart) {
    createChart();
    return;
  }

  chart.data.labels = chartData.value.labels;
  chart.data.datasets[0].data = chartData.value.data;
  chart.update();
}

onMounted(() => {
  if (chartData.value.labels.length > 0) {
    createChart();
  }
});

onUnmounted(() => {
  if (chart) {
    chart.destroy();
    chart = null;
  }
});

watch(
  chartData,
  () => {
    updateChart();
  },
  { deep: true, flush: "post" }
);

watch(
  () => appStore.darkMode,
  () => {
    createChart();
  }
);
</script>

<template>
  <div class="relative w-full h-full">
    <div
      v-if="loading"
      class="flex items-center justify-center h-full text-gray-500 dark:text-gray-400 text-sm"
    >
      Loading...
    </div>
    <div
      v-else-if="categories.length === 0"
      class="flex items-center justify-center h-full text-gray-400 dark:text-gray-500 text-sm"
    >
      No data
    </div>
    <canvas v-else ref="canvasRef" />
  </div>
</template>
