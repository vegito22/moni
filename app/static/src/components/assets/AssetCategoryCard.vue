<script setup lang="ts">
import type { AssetCategory } from "@/types";
import { useLocale } from "@/composables/useLocale";

const props = defineProps<{
  category: AssetCategory;
  colorIndex: number;
}>();

const emit = defineEmits<{
  delete: [];
  addSubcategory: [];
  editValue: [
    categoryId: number,
    subcategoryId: number,
    name: string,
    value: number
  ];
}>();

const { formatCurrency } = useLocale();

const colorSchemes = [
  {
    bg: "bg-blue-100 dark:bg-blue-900",
    text: "text-blue-600 dark:text-blue-300",
  },
  {
    bg: "bg-teal-100 dark:bg-teal-900",
    text: "text-teal-600 dark:text-teal-300",
  },
  {
    bg: "bg-purple-100 dark:bg-purple-900",
    text: "text-purple-600 dark:text-purple-300",
  },
  {
    bg: "bg-amber-100 dark:bg-amber-900",
    text: "text-amber-600 dark:text-amber-300",
  },
  {
    bg: "bg-rose-100 dark:bg-rose-900",
    text: "text-rose-600 dark:text-rose-300",
  },
  {
    bg: "bg-indigo-100 dark:bg-indigo-900",
    text: "text-indigo-600 dark:text-indigo-300",
  },
  {
    bg: "bg-emerald-100 dark:bg-emerald-900",
    text: "text-emerald-600 dark:text-emerald-300",
  },
];

const colorScheme = colorSchemes[props.colorIndex % colorSchemes.length];

function getCategoryIcon(name: string): string {
  const nameLower = name.toLowerCase();
  if (nameLower.includes("real estate")) return "home";
  if (nameLower.includes("stock")) return "chart";
  if (nameLower.includes("bond")) return "document";
  if (nameLower.includes("cash")) return "cash";
  if (nameLower.includes("crypto")) return "crypto";
  return "cube";
}

const iconType = getCategoryIcon(props.category.name);
</script>

<template>
  <div
    class="bg-white dark:bg-slate-800 rounded-xl border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow overflow-hidden"
  >
    <!-- Card Header -->
    <div class="p-5 border-b border-gray-100 dark:border-slate-700">
      <div class="flex items-start gap-4">
        <div
          :class="[
            'flex-shrink-0 w-12 h-12 rounded-lg flex items-center justify-center',
            colorScheme.bg,
          ]"
        >
          <!-- Home icon -->
          <svg
            v-if="iconType === 'home'"
            :class="['w-6 h-6', colorScheme.text]"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"
            />
          </svg>
          <!-- Chart icon -->
          <svg
            v-else-if="iconType === 'chart'"
            :class="['w-6 h-6', colorScheme.text]"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"
            />
          </svg>
          <!-- Default cube icon -->
          <svg
            v-else
            :class="['w-6 h-6', colorScheme.text]"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"
            />
          </svg>
        </div>
        <div class="flex-1 min-w-0">
          <h4
            class="text-lg font-semibold text-gray-900 dark:text-gray-100 truncate"
          >
            {{ category.name }}
          </h4>
          <p
            v-if="category.description"
            class="mt-1 text-sm text-gray-500 dark:text-gray-400 truncate"
          >
            {{ category.description }}
          </p>
        </div>
      </div>
    </div>

    <!-- Card Body -->
    <div class="p-5">
      <dl class="grid grid-cols-2 gap-4 text-sm">
        <div>
          <dt class="text-gray-500 dark:text-gray-400 font-medium">
            Total Value
          </dt>
          <dd class="mt-1 text-lg font-bold text-gray-900 dark:text-gray-100">
            {{ formatCurrency(category.totalValue || 0) }}
          </dd>
        </div>
        <div>
          <dt class="text-gray-500 dark:text-gray-400 font-medium">
            Subcategories
          </dt>
          <dd class="mt-1 text-lg font-bold text-gray-900 dark:text-gray-100">
            {{ category.subcategories?.length || 0 }}
          </dd>
        </div>
      </dl>

      <!-- Subcategories List -->
      <div
        v-if="category.subcategories?.length"
        class="mt-4 pt-4 border-t border-gray-100 dark:border-slate-700"
      >
        <h5
          class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-3"
        >
          Subcategories
        </h5>
        <ul class="space-y-2">
          <li
            v-for="sub in category.subcategories"
            :key="sub.id"
            class="flex items-center justify-between py-2 px-3 bg-gray-50 dark:bg-slate-700/50 rounded-lg group"
          >
            <span
              class="text-sm text-gray-700 dark:text-gray-300 font-medium truncate"
            >
              {{ sub.name }}
            </span>
            <div class="flex items-center gap-2 ml-2">
              <span
                class="text-sm font-semibold text-gray-900 dark:text-gray-100"
              >
                {{ formatCurrency(sub.value) }}
              </span>
              <button
                @click="
                  emit(
                    'editValue',
                    category.id,
                    sub.id,
                    sub.name,
                    sub.value || 0
                  )
                "
                class="p-1 text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 opacity-0 group-hover:opacity-100 transition-opacity"
                title="Edit value"
              >
                <svg
                  class="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z"
                  />
                </svg>
              </button>
            </div>
          </li>
        </ul>
      </div>

      <div
        v-else
        class="mt-4 pt-4 border-t border-gray-100 dark:border-slate-700"
      >
        <p class="text-sm text-gray-400 dark:text-gray-500 italic">
          No subcategories yet
        </p>
      </div>
    </div>

    <!-- Card Footer -->
    <div
      class="px-5 py-3 bg-gray-50 dark:bg-slate-700/30 border-t border-gray-100 dark:border-slate-700 flex items-center justify-end gap-2"
    >
      <button
        @click="emit('addSubcategory')"
        class="px-3 py-1.5 text-xs font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 hover:bg-blue-50 dark:hover:bg-blue-900/30 rounded-md transition-colors"
      >
        + Add Subcategory
      </button>
      <button
        @click="emit('delete')"
        class="px-3 py-1.5 text-xs font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 hover:bg-red-50 dark:hover:bg-red-900/30 rounded-md transition-colors"
      >
        Delete
      </button>
    </div>
  </div>
</template>
