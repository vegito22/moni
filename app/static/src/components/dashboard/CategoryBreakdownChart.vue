<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import { Chart } from "chart.js/auto";
import { useAppStore } from "@/stores/app";
import { useLocale } from "@/composables/useLocale";

interface ChartData {
  labels: string[];
  data: number[];
}

const props = defineProps<{
  data: ChartData;
  loading: boolean;
}>();

const appStore = useAppStore();
const { formatCurrency, formatPercentage } = useLocale();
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
  "#ec4899",
  "#f97316",
  "#84cc16",
  "#06b6d4",
  "#a855f7",
];

function getChartConfig(): any {
  const isDark = appStore.darkMode;
  const textColor = isDark ? "#cbd5e1" : "#64748b";

  return {
    type: "pie",
    data: {
      labels: props.data.labels,
      datasets: [
        {
          data: props.data.data,
          backgroundColor: colors.slice(0, props.data.labels.length),
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: "right",
          labels: {
            color: textColor,
            usePointStyle: true,
            padding: 10,
            font: { size: 11 },
          },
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
  if (!canvasRef.value) return;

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

  chart.data.labels = props.data.labels;
  chart.data.datasets[0].data = props.data.data;
  chart.update();
}

onMounted(() => {
  if (props.data.labels.length > 0) {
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
  [() => props.data, () => props.loading],
  async ([newData, newLoading]) => {
    // Only update chart when loading is complete and we have data
    if (!newLoading && newData?.labels && newData.labels.length > 0) {
      await nextTick();
      updateChart();
    }
  },
  { deep: true }
);

watch(
  () => appStore.darkMode,
  () => {
    createChart();
  }
);
</script>

<template>
  <div class="w-full h-full">
    <div
      v-if="loading"
      class="flex items-center justify-center h-full text-gray-500 dark:text-gray-400"
    >
      Loading chart...
    </div>
    <canvas v-else ref="canvasRef" />
  </div>
</template>
