import { ref, computed } from "vue";
import { defineStore } from "pinia";
import type { AssetCategory, AssetCategoryInput, AssetValueHistoryEntry } from "@/types";
import { api } from "@/services/api";

export const useAssetsStore = defineStore("assets", () => {
  // State
  const categories = ref<AssetCategory[]>([]);
  const history = ref<AssetValueHistoryEntry[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);

  // Getters
  const totalValue = computed(() => {
    return categories.value.reduce(
      (sum, cat) => sum + (cat.totalValue || 0),
      0
    );
  });

  const categoryCount = computed(() => categories.value.length);

  const categoriesWithValues = computed(() => {
    return categories.value.filter((cat) => (cat.totalValue || 0) > 0);
  });

  // Actions
  async function fetchCategories() {
    loading.value = true;
    error.value = null;

    try {
      const data = await api.getAssetCategories();

      // Fetch values for each category/subcategory in parallel
      await Promise.all(
        data.map(async (category) => {
          if (category.subcategories && category.subcategories.length > 0) {
            // Fetch subcategory values
            await Promise.all(
              category.subcategories.map(async (sub) => {
                try {
                  const valueData = await api.getSubcategoryValue(
                    category.id,
                    sub.id
                  );
                  sub.value = valueData.value || 0;
                } catch {
                  sub.value = 0;
                }
              })
            );
            // Calculate total from subcategories
            category.totalValue = category.subcategories.reduce(
              (sum, sub) => sum + (sub.value || 0),
              0
            );
          } else {
            // Fetch category value directly
            try {
              const valueData = await api.getCategoryValue(category.id);
              category.value = valueData.value || 0;
              category.totalValue = category.value;
            } catch {
              category.value = 0;
              category.totalValue = 0;
            }
          }
        })
      );

      categories.value = data;
    } catch (e) {
      error.value =
        e instanceof Error ? e.message : "Failed to fetch asset categories";
      console.error("Error fetching asset categories:", e);
    } finally {
      loading.value = false;
    }
  }

  async function createCategory(input: AssetCategoryInput) {
    try {
      await api.createAssetCategory(input);
      await fetchCategories(); // Refresh list
    } catch (e) {
      throw e;
    }
  }

  async function deleteCategory(categoryId: number) {
    try {
      await api.deleteAssetCategory(categoryId);
      await fetchCategories(); // Refresh list
    } catch (e) {
      throw e;
    }
  }

  async function updateSubcategoryValue(
    categoryId: number,
    subcategoryId: number,
    value: number
  ) {
    try {
      await api.setSubcategoryValue(categoryId, subcategoryId, value);
      await Promise.all([fetchCategories(), fetchHistory()]);
    } catch (e) {
      throw e;
    }
  }

  async function createSubcategory(
    categoryId: number,
    name: string,
    description: string = ""
  ) {
    try {
      await api.createAssetSubcategory(categoryId, name, description);
      await fetchCategories(); // Refresh to get updated subcategories
    } catch (e) {
      throw e;
    }
  }

  async function fetchHistory() {
    try {
      history.value = await api.getAssetValueHistory();
    } catch (e) {
      console.error("Error fetching asset value history:", e);
    }
  }

  return {
    // State
    categories,
    history,
    loading,
    error,

    // Getters
    totalValue,
    categoryCount,
    categoriesWithValues,

    // Actions
    fetchCategories,
    fetchHistory,
    createCategory,
    deleteCategory,
    updateSubcategoryValue,
    createSubcategory,
  };
});
