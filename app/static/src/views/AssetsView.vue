<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import BaseCard from "@/components/shared/BaseCard.vue";
import EmptyState from "@/components/shared/EmptyState.vue";
import BaseModal from "@/components/shared/BaseModal.vue";
import AssetCategoryCard from "@/components/assets/AssetCategoryCard.vue";
import AssetDistributionChart from "@/components/assets/AssetDistributionChart.vue";
import AssetValueHistoryChart from "@/components/assets/AssetValueHistoryChart.vue";
import { useAssetsStore } from "@/stores/assets";
import { useToast } from "@/composables/useToast";

const assetsStore = useAssetsStore();
const toast = useToast();

// Add category modal state
const showAddModal = ref(false);
const newCategoryName = ref("");
const newCategoryDescription = ref("");

// Edit value modal state
const showEditModal = ref(false);
const editingCategory = ref<{
  categoryId: number;
  subcategoryId: number;
  name: string;
  value: number;
} | null>(null);
const editValue = ref(0);

// Add subcategory modal state
const showAddSubcategoryModal = ref(false);
const subcategoryForm = ref({ categoryId: 0, name: "", description: "" });

// Value visibility
const showValue = ref(false);

// Net worth chart time range
const timeRange = ref<"lifetime" | "1y">("lifetime");

const filteredHistory = computed(() => {
  const h = assetsStore.history;
  if (timeRange.value === "1y") {
    const oneYearAgo = new Date();
    oneYearAgo.setFullYear(oneYearAgo.getFullYear() - 1);
    return h.filter((entry) => new Date(entry.captured_at) >= oneYearAgo);
  }
  return h;
});

onMounted(() => {
  assetsStore.fetchCategories();
  assetsStore.fetchHistory();
});

function formatCompact(value: number): string {
  const abs = Math.abs(value);
  const sign = value < 0 ? "-" : "";
  if (abs >= 1_000_000) return `${sign}$${(abs / 1_000_000).toFixed(1)}M`;
  if (abs >= 100_000) return `${sign}$${(abs / 1_000).toFixed(0)}K`;
  if (abs >= 1_000) return `${sign}$${(abs / 1_000).toFixed(1)}K`;
  if (abs >= 100) return `${sign}$${Math.round(abs)}`;
  return `${sign}$${abs.toFixed(2)}`;
}

const formattedTotalValue = computed(() => {
  if (!showValue.value) return "******";
  return formatCompact(assetsStore.totalValue);
});

const valueChange = computed(() => {
  const h = assetsStore.history;
  if (h.length < 2) return null;
  const latest = h[h.length - 1].total_value;
  const previous = h[h.length - 2].total_value;
  const change = latest - previous;
  const percentChange = previous !== 0 ? (change / previous) * 100 : 0;
  return { change, percentChange };
});

const formattedValueChange = computed(() => {
  if (!valueChange.value) return "—";
  const { change } = valueChange.value;
  const prefix = change >= 0 ? "+" : "";
  return prefix + formatCompact(Math.abs(change));
});

const valueChangeSubtext = computed(() => {
  if (!valueChange.value) return "No previous data";
  const { percentChange } = valueChange.value;
  const prefix = percentChange >= 0 ? "+" : "";
  return `${prefix}${percentChange.toFixed(1)}% from last update`;
});

async function handleAddCategory() {
  if (!newCategoryName.value.trim()) {
    toast.error("Category name is required");
    return;
  }

  try {
    await assetsStore.createCategory({
      name: newCategoryName.value.trim(),
      description: newCategoryDescription.value.trim() || undefined,
    });
    toast.success("Category added successfully!");
    showAddModal.value = false;
    newCategoryName.value = "";
    newCategoryDescription.value = "";
  } catch {
    toast.error("Failed to add category");
  }
}

async function handleDeleteCategory(categoryId: number, categoryName: string) {
  if (!confirm(`Are you sure you want to delete "${categoryName}"?`)) return;

  try {
    await assetsStore.deleteCategory(categoryId);
    toast.success("Category deleted successfully!");
  } catch {
    toast.error("Failed to delete category");
  }
}

function openEditModal(
  categoryId: number,
  subcategoryId: number,
  name: string,
  value: number
) {
  editingCategory.value = { categoryId, subcategoryId, name, value };
  editValue.value = value;
  showEditModal.value = true;
}

async function handleUpdateValue() {
  if (!editingCategory.value) return;

  try {
    await assetsStore.updateSubcategoryValue(
      editingCategory.value.categoryId,
      editingCategory.value.subcategoryId,
      editValue.value
    );
    toast.success(`Updated ${editingCategory.value.name} value`);
    showEditModal.value = false;
    editingCategory.value = null;
  } catch {
    toast.error("Failed to update value");
  }
}

function openAddSubcategoryModal(categoryId: number) {
  subcategoryForm.value = { categoryId, name: "", description: "" };
  showAddSubcategoryModal.value = true;
}

async function handleAddSubcategory() {
  if (!subcategoryForm.value.name.trim()) {
    toast.error("Subcategory name is required");
    return;
  }

  try {
    await assetsStore.createSubcategory(
      subcategoryForm.value.categoryId,
      subcategoryForm.value.name.trim(),
      subcategoryForm.value.description.trim()
    );
    toast.success("Subcategory added successfully!");
    showAddSubcategoryModal.value = false;
    subcategoryForm.value = { categoryId: 0, name: "", description: "" };
  } catch {
    toast.error("Failed to add subcategory");
  }
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header Card -->
    <BaseCard gradient gradient-from="#14b8a6" gradient-to="#0f766e">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold mb-2">Assets</h1>
          <p class="opacity-90">Track and manage your asset portfolio.</p>
        </div>
        <button
          @click="showAddModal = true"
          class="px-4 py-2 bg-white/20 hover:bg-white/30 rounded-lg transition-colors"
        >
          + Add Category
        </button>
      </div>
    </BaseCard>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
      <div
        class="bg-white dark:bg-slate-800 rounded-xl px-5 py-4 border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow cursor-pointer flex flex-col justify-center"
        @click="showValue = !showValue"
      >
        <p class="text-xs font-medium text-gray-500 dark:text-gray-400">
          {{ showValue ? "Total Value" : "Click to view" }}
        </p>
        <p class="mt-1 text-2xl font-bold text-gray-900 dark:text-gray-100">
          {{ formattedTotalValue }}
        </p>
        <p class="mt-0.5 text-xs text-gray-500 dark:text-gray-400">
          Combined assets
        </p>
      </div>
      <div
        class="md:col-span-3 bg-white dark:bg-slate-800 rounded-xl p-4 border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow"
      >
        <div class="flex items-center justify-between mb-2">
          <span
            class="text-sm font-medium"
            :class="
              valueChange && valueChange.percentChange >= 0
                ? 'text-green-500'
                : valueChange && valueChange.percentChange < 0
                  ? 'text-red-500'
                  : 'text-gray-500 dark:text-gray-400'
            "
          >
            {{ valueChangeSubtext }}
          </span>
          <div class="flex bg-gray-100 dark:bg-slate-700 rounded-lg p-0.5">
            <button
              @click="timeRange = '1y'"
              class="px-2 py-0.5 text-xs font-medium rounded-md transition-colors"
              :class="
                timeRange === '1y'
                  ? 'bg-white dark:bg-slate-600 text-gray-900 dark:text-gray-100 shadow-sm'
                  : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
              "
            >
              1Y
            </button>
            <button
              @click="timeRange = 'lifetime'"
              class="px-2 py-0.5 text-xs font-medium rounded-md transition-colors"
              :class="
                timeRange === 'lifetime'
                  ? 'bg-white dark:bg-slate-600 text-gray-900 dark:text-gray-100 shadow-sm'
                  : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
              "
            >
              All
            </button>
          </div>
        </div>
        <div class="relative h-36">
          <AssetValueHistoryChart
            v-if="filteredHistory.length > 0"
            :history="filteredHistory"
            compact
          />
          <div
            v-else
            class="flex items-center justify-center h-full text-xs text-gray-400 dark:text-gray-500"
          >
            No history data
          </div>
        </div>
      </div>
      <div
        class="bg-white dark:bg-slate-800 rounded-xl p-6 border border-gray-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-shadow"
      >
        <h3 class="text-sm font-medium text-gray-500 dark:text-gray-400 mb-4">
          Distribution
        </h3>
        <div class="relative h-32">
          <AssetDistributionChart
            :categories="assetsStore.categoriesWithValues"
            :loading="assetsStore.loading"
          />
        </div>
      </div>
    </div>

    <!-- Categories Grid -->
    <div
      v-if="assetsStore.loading"
      class="text-center py-12 text-gray-500 dark:text-gray-400"
    >
      Loading asset categories...
    </div>

    <EmptyState
      v-else-if="assetsStore.categories.length === 0"
      title="No Asset Categories"
      message="Get started by adding your first category."
      icon="empty"
      action-label="Add Category"
      @action="showAddModal = true"
    />

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <AssetCategoryCard
        v-for="(category, index) in assetsStore.categories"
        :key="category.id"
        :category="category"
        :color-index="index"
        @delete="handleDeleteCategory(category.id, category.name)"
        @add-subcategory="openAddSubcategoryModal(category.id)"
        @edit-value="openEditModal"
      />
    </div>

    <!-- Add Category Modal -->
    <BaseModal
      :open="showAddModal"
      title="Add Asset Category"
      @close="showAddModal = false"
    >
      <form @submit.prevent="handleAddCategory" class="space-y-4">
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
          >
            Category Name
          </label>
          <input
            v-model="newCategoryName"
            type="text"
            required
            placeholder="e.g., Real Estate, Stocks"
            class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
        </div>
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
          >
            Description (optional)
          </label>
          <textarea
            v-model="newCategoryDescription"
            rows="2"
            placeholder="Brief description..."
            class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
        </div>
      </form>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            @click="showAddModal = false"
            class="px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-700 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            @click="handleAddCategory"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors"
          >
            Add Category
          </button>
        </div>
      </template>
    </BaseModal>

    <!-- Edit Value Modal -->
    <BaseModal
      :open="showEditModal"
      :title="`Edit ${editingCategory?.name || ''} Value`"
      @close="showEditModal = false"
    >
      <form @submit.prevent="handleUpdateValue" class="space-y-4">
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
          >
            Value
          </label>
          <input
            v-model.number="editValue"
            type="number"
            step="0.01"
            min="0"
            required
            class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
        </div>
      </form>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            @click="showEditModal = false"
            class="px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-700 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            @click="handleUpdateValue"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors"
          >
            Update Value
          </button>
        </div>
      </template>
    </BaseModal>

    <!-- Add Subcategory Modal -->
    <BaseModal
      :open="showAddSubcategoryModal"
      title="Add Subcategory"
      @close="showAddSubcategoryModal = false"
    >
      <form @submit.prevent="handleAddSubcategory" class="space-y-4">
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
          >
            Subcategory Name
          </label>
          <input
            v-model="subcategoryForm.name"
            type="text"
            required
            placeholder="e.g., Apartment, Tech Stocks"
            class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
        </div>
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
          >
            Description (optional)
          </label>
          <textarea
            v-model="subcategoryForm.description"
            rows="2"
            placeholder="Brief description..."
            class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
          />
        </div>
      </form>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            @click="showAddSubcategoryModal = false"
            class="px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-700 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            @click="handleAddSubcategory"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors"
          >
            Add Subcategory
          </button>
        </div>
      </template>
    </BaseModal>
  </div>
</template>
