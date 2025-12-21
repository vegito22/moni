<script setup lang="ts">
import { ref, onMounted } from "vue";
import BaseCard from "@/components/shared/BaseCard.vue";
import { useProfileStore } from "@/stores/profile";
import { useToast } from "@/composables/useToast";

const profileStore = useProfileStore();
const toast = useToast();

// Form state
const displayName = ref("");
const email = ref("");
const currency = ref("USD");
const dateFormat = ref("YYYY-MM-DD");
const loading = ref(false);
const error = ref<string | null>(null);

// AI Provider state
const aiProviderUrl = ref("");
const aiModelName = ref("");
const aiAuthorization = ref("");
const aiLoading = ref(false);
const aiError = ref<string | null>(null);
const aiSuccess = ref<string | null>(null);

// Financial Settings state
const monthlyBudget = ref<number | null>(null);
const monthlyIncome = ref<number | null>(null);
const fixedMonthlyExpenses = ref<number | null>(null);
const financialLoading = ref(false);
const financialError = ref<string | null>(null);
const financialSuccess = ref<string | null>(null);

onMounted(() => {
  loadProfile();
});

function loadProfile() {
  if (profileStore.profile) {
    displayName.value = profileStore.profile.display_name;
    email.value = profileStore.profile.email;

    // Load preferences - check preferences object first, then fall back to direct fields
    if (profileStore.profile.preferences?.currency) {
      currency.value = profileStore.profile.preferences.currency;
    } else {
      currency.value = profileStore.profile.currency;
    }

    if (profileStore.profile.preferences?.date_format) {
      dateFormat.value = profileStore.profile.preferences.date_format;
    } else {
      dateFormat.value = profileStore.profile.date_format;
    }

    // Load AI provider preferences
    if (profileStore.profile.preferences?.ai_provider) {
      const aiProvider = profileStore.profile.preferences.ai_provider;
      aiProviderUrl.value = aiProvider.url || "";
      aiModelName.value = aiProvider.model || "";
      aiAuthorization.value = aiProvider.authorization || "";
    }

    // Load financial settings
    if (profileStore.profile.preferences?.financial) {
      const financial = profileStore.profile.preferences.financial;
      monthlyBudget.value = financial.monthly_budget ?? null;
      monthlyIncome.value = financial.monthly_income ?? null;
      fixedMonthlyExpenses.value = financial.fixed_monthly_expenses ?? null;
    }
  }
}

async function saveProfile() {
  if (!displayName.value || !email.value) {
    error.value = "Display name and email are required";
    return;
  }

  loading.value = true;
  error.value = null;

  try {
    const profile = profileStore.profile;
    if (!profile) {
      error.value = "Profile not found";
      return;
    }

    // Get existing preferences or create new object
    const existingPreferences = profile.preferences || {};

    // Update preferences with currency and date format
    const updatedPreferences = {
      ...existingPreferences,
      currency: currency.value,
      date_format: dateFormat.value,
    };

    await profileStore.updateProfile(profile.user_id, {
      display_name: displayName.value,
      email: email.value,
      preferences: updatedPreferences,
    });
    toast.success("Profile updated successfully!");
  } catch (err: any) {
    error.value = err.message || "Failed to update profile";
    toast.error(error.value || "");
  } finally {
    loading.value = false;
  }
}

async function saveAIProvider() {
  aiLoading.value = true;
  aiError.value = null;
  aiSuccess.value = null;

  try {
    const profile = profileStore.profile;
    if (!profile) {
      aiError.value = "Profile not found";
      return;
    }

    // Get existing preferences or create new object
    const existingPreferences = profile.preferences || {};

    // Create AI provider configuration
    const aiProviderConfig = {
      url: aiProviderUrl.value,
      model: aiModelName.value,
      authorization: aiAuthorization.value,
    };

    // Update preferences with AI provider
    const updatedPreferences = {
      ...existingPreferences,
      ai_provider: aiProviderConfig,
    };

    await profileStore.updateProfile(profile.user_id, {
      preferences: updatedPreferences,
    });

    aiSuccess.value = "AI Provider configuration saved successfully!";
    toast.success("AI Provider updated!");
  } catch (err: any) {
    aiError.value = err.message || "Failed to save AI provider";
    toast.error(aiError.value || "");
  } finally {
    aiLoading.value = false;
  }
}

async function saveFinancialSettings() {
  financialLoading.value = true;
  financialError.value = null;
  financialSuccess.value = null;

  try {
    const profile = profileStore.profile;
    if (!profile) {
      financialError.value = "Profile not found";
      return;
    }

    // Get existing preferences or create new object
    const existingPreferences = profile.preferences || {};

    // Create financial settings configuration
    const financialConfig = {
      monthly_budget: monthlyBudget.value,
      monthly_income: monthlyIncome.value,
      fixed_monthly_expenses: fixedMonthlyExpenses.value,
    };

    // Update preferences with financial settings
    const updatedPreferences = {
      ...existingPreferences,
      financial: financialConfig,
    };

    await profileStore.updateProfile(profile.user_id, {
      preferences: updatedPreferences,
    });

    financialSuccess.value = "Financials saved successfully!";
    toast.success("Financials updated!");
  } catch (err: any) {
    financialError.value = err.message || "Failed to save financials";
    toast.error(financialError.value || "");
  } finally {
    financialLoading.value = false;
  }
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header Card -->
    <BaseCard gradient gradient-from="#6366f1" gradient-to="#4f46e5">
      <h1 class="text-2xl font-bold mb-2">Profile & Settings</h1>
      <p class="opacity-90">Manage your account preferences.</p>
    </BaseCard>

    <!-- Financials -->
    <BaseCard>
      <div class="flex items-center gap-3 mb-4">
        <div class="p-2 bg-green-100 dark:bg-green-900/30 rounded-lg">
          <svg
            class="w-5 h-5 text-green-600 dark:text-green-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100">
            Financials
          </h2>
          <p class="text-sm text-gray-500 dark:text-gray-400">
            Set your monthly income and budget targets
          </p>
        </div>
      </div>

      <form @submit.prevent="saveFinancialSettings" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Monthly Income
            </label>
            <div class="relative">
              <span
                class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400"
              >
                $
              </span>
              <input
                v-model.number="monthlyIncome"
                type="number"
                min="0"
                step="0.01"
                placeholder="5000.00"
                class="w-full pl-7 pr-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">
              Your total monthly take-home pay
            </p>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Monthly Budget
            </label>
            <div class="relative">
              <span
                class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400"
              >
                $
              </span>
              <input
                v-model.number="monthlyBudget"
                type="number"
                min="0"
                step="0.01"
                placeholder="3000.00"
                class="w-full pl-7 pr-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">
              Your target spending limit per month
            </p>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Fixed Expenses
            </label>
            <div class="relative">
              <span
                class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400"
              >
                $
              </span>
              <input
                v-model.number="fixedMonthlyExpenses"
                type="number"
                min="0"
                step="0.01"
                placeholder="1500.00"
                class="w-full pl-7 pr-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">
              Rent, utilities, subscriptions, etc.
            </p>
          </div>
        </div>

        <div
          v-if="financialError"
          class="p-3 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-200 rounded-lg text-sm"
        >
          {{ financialError }}
        </div>
        <div
          v-if="financialSuccess"
          class="p-3 bg-green-50 dark:bg-green-900/20 text-green-800 dark:text-green-200 rounded-lg text-sm"
        >
          {{ financialSuccess }}
        </div>
        <button
          type="submit"
          :disabled="financialLoading"
          class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50"
        >
          {{ financialLoading ? "Saving..." : "Save Financials" }}
        </button>
      </form>
    </BaseCard>

    <!-- Side by Side: Profile Info and AI Provider -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <!-- Profile Form -->
      <BaseCard>
        <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
          Profile Information
        </h2>
        <form @submit.prevent="saveProfile" class="space-y-4">
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Display Name
            </label>
            <input
              v-model="displayName"
              type="text"
              placeholder="Your display name"
              required
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Email
            </label>
            <input
              v-model="email"
              type="email"
              placeholder="your@email.com"
              required
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Currency
            </label>
            <select
              v-model="currency"
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            >
              <option value="USD">USD ($)</option>
              <option value="EUR">EUR (€)</option>
              <option value="GBP">GBP (£)</option>
              <option value="INR">INR (₹)</option>
              <option value="JPY">JPY (¥)</option>
              <option value="AUD">AUD ($)</option>
            </select>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Date Format
            </label>
            <select
              v-model="dateFormat"
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            >
              <option value="YYYY-MM-DD">YYYY-MM-DD</option>
              <option value="MM/DD/YYYY">MM/DD/YYYY</option>
              <option value="DD/MM/YYYY">DD/MM/YYYY</option>
            </select>
          </div>
          <div
            v-if="error"
            class="p-3 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-200 rounded-lg text-sm"
          >
            {{ error }}
          </div>
          <button
            type="submit"
            :disabled="loading"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors disabled:opacity-50"
          >
            {{ loading ? "Saving..." : "Save Profile" }}
          </button>
        </form>
      </BaseCard>

      <!-- AI Provider Configuration -->
      <BaseCard>
        <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
          AI Provider Configuration
        </h2>
        <form @submit.prevent="saveAIProvider" class="space-y-4">
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Provider URL
            </label>
            <input
              v-model="aiProviderUrl"
              type="url"
              placeholder="https://api.openai.com/v1/chat/completions"
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Model Name
            </label>
            <input
              v-model="aiModelName"
              type="text"
              placeholder="gpt-4-turbo-preview"
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >
              Authorization Header
            </label>
            <input
              v-model="aiAuthorization"
              type="password"
              placeholder="Bearer sk-..."
              class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">
              This will be stored securely in your preferences
            </p>
          </div>
          <div
            v-if="aiError"
            class="p-3 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-200 rounded-lg text-sm"
          >
            {{ aiError }}
          </div>
          <div
            v-if="aiSuccess"
            class="p-3 bg-green-50 dark:bg-green-900/20 text-green-800 dark:text-green-200 rounded-lg text-sm"
          >
            {{ aiSuccess }}
          </div>
          <button
            type="submit"
            :disabled="aiLoading"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors disabled:opacity-50"
          >
            {{ aiLoading ? "Saving..." : "Save AI Provider" }}
          </button>
        </form>
      </BaseCard>
    </div>
  </div>
</template>
