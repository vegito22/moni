<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import { Chart } from "chart.js/auto";
import { useAppStore } from "@/stores/app";
import { useLocale } from "@/composables/useLocale";

interface ChartDataset {
  type?: "bar" | "line";
  label: string;
  data: number[];
  backgroundColor: string;
  borderColor: string;
  borderWidth: number;
  borderDash?: number[];
  pointRadius?: number;
  pointHoverRadius?: number;
  fill?: boolean;
  stack?: string;
}

interface ChartData {
  labels: string[];
  rawLabels?: string[]; // YYYY-MM format for navigation
  datasets: ChartDataset[];
  monthlyBudget?: number | null;
}

const props = defineProps<{
  data: ChartData;
  loading: boolean;
}>();

const emit = defineEmits<{
  barClick: [month: string];
}>();

const appStore = useAppStore();
const { formatCurrency } = useLocale();
const canvasRef = ref<HTMLCanvasElement | null>(null);
let chart: Chart | null = null;

function getChartConfig(): any {
  const isDark = appStore.darkMode;
  const textColor = isDark ? "#cbd5e1" : "#64748b";
  const gridColor = isDark ? "#334155" : "#e2e8f0";

  return {
    type: "bar",
    data: {
      labels: props.data.labels,
      datasets: props.data.datasets,
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: "index",
        intersect: false,
      },
      onClick: (_event: any, elements: any[]) => {
        if (elements.length > 0) {
          const index = elements[0].index;
          // Use rawLabels (YYYY-MM) for navigation, fallback to labels
          const month = props.data.rawLabels?.[index] ?? props.data.labels[index];
          emit("barClick", month);
        }
      },
      plugins: {
        legend: {
          labels: {
            color: textColor,
            usePointStyle: true,
            padding: 15,
            font: { size: 11 },
            filter: (legendItem: any, chartData: any) => {
              // Show all items in legend
              return true;
            },
          },
          position: "bottom",
        },
        tooltip: {
          backgroundColor: isDark ? "#1e293b" : "#ffffff",
          titleColor: isDark ? "#e2e8f0" : "#1e293b",
          bodyColor: isDark ? "#cbd5e1" : "#475569",
          borderColor: isDark ? "#334155" : "#e2e8f0",
          borderWidth: 1,
          padding: 12,
          displayColors: true,
          callbacks: {
            title: (tooltipItems: any[]) => {
              // Calculate total expenses only (exclude Budget and Income lines)
              let expenseTotal = 0;
              tooltipItems.forEach((item) => {
                const label = item.dataset?.label || "";
                if (label !== "Budget" && label !== "Income") {
                  expenseTotal += item.parsed?.y || 0;
                }
              });
              return `${tooltipItems[0]?.label || ""} - Expenses: ${formatCurrency(expenseTotal)}`;
            },
            label: (context: any) => {
              let label = context.dataset?.label || "";
              if (label) label += ": ";
              if (context.parsed?.y != null) {
                label += formatCurrency(context.parsed.y);
              }
              return label;
            },
          },
        },
      },
      scales: {
        y: {
          stacked: true,
          min: 0,
          ticks: {
            color: textColor,
            callback: (value: any) => formatCurrency(value),
          },
          grid: {
            color: gridColor,
          },
          beginAtZero: true,
        },
        x: {
          stacked: true,
          ticks: { color: textColor },
          grid: {
            color: gridColor,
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
  chart.data.datasets = props.data.datasets as any;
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
