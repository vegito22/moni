<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from "vue";
import { Chart } from "chart.js/auto";
import { useAppStore } from "@/stores/app";
import { useLocale } from "@/composables/useLocale";
import type { AssetValueHistoryEntry } from "@/types";

const props = withDefaults(
  defineProps<{
    history: AssetValueHistoryEntry[];
    compact?: boolean;
  }>(),
  { compact: false }
);

const appStore = useAppStore();
const { formatCurrency } = useLocale();
const canvasRef = ref<HTMLCanvasElement | null>(null);
let chart: Chart | null = null;

const chartData = computed(() => ({
  labels: props.history.map((h) => {
    const d = new Date(h.captured_at);
    return d.toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  }),
  data: props.history.map((h) => h.total_value),
}));

function getChartConfig(): any {
  const isDark = appStore.darkMode;
  const textColor = isDark ? "#cbd5e1" : "#64748b";
  const gridColor = isDark ? "#334155" : "#e2e8f0";

  return {
    type: "line",
    data: {
      labels: chartData.value.labels,
      datasets: [
        {
          label: "Total Asset Value",
          data: chartData.value.data,
          borderColor: "#14b8a6",
          backgroundColor: isDark
            ? "rgba(20, 184, 166, 0.15)"
            : "rgba(20, 184, 166, 0.1)",
          fill: true,
          tension: 0.3,
          borderWidth: props.compact ? 2 : 3,
          pointBackgroundColor: "#14b8a6",
          pointBorderColor: isDark ? "#1e293b" : "#ffffff",
          pointBorderWidth: props.compact ? 1 : 2,
          pointRadius: props.compact ? 0 : 4,
          pointHoverRadius: props.compact ? 4 : 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: "index",
        intersect: false,
      },
      layout: props.compact ? { padding: { left: 0, right: 0, top: 4, bottom: 0 } } : undefined,
      scales: {
        x: {
          display: !props.compact,
          ticks: { color: textColor },
          grid: { color: gridColor },
        },
        y: {
          display: !props.compact,
          ticks: {
            color: textColor,
            callback: (value: number) => formatCurrency(value),
          },
          grid: { color: gridColor },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: isDark ? "#1e293b" : "#ffffff",
          titleColor: isDark ? "#e2e8f0" : "#1e293b",
          bodyColor: isDark ? "#cbd5e1" : "#475569",
          borderColor: isDark ? "#334155" : "#e2e8f0",
          borderWidth: 1,
          callbacks: {
            label: (context: any) => {
              return `Net Worth: ${formatCurrency(context.parsed.y)}`;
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
  <div class="w-full h-full">
    <div
      v-if="history.length === 0"
      class="flex items-center justify-center h-full text-gray-400 dark:text-gray-500 text-sm"
    >
      No history data
    </div>
    <canvas v-else ref="canvasRef" />
  </div>
</template>
