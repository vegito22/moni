<template>
  <BaseModal
    :open="open"
    :title="'Create Your Profile'"
    @close="close"
    @backdrop-click="close"
  >
    <form @submit.prevent="handleSubmit" class="space-y-4">
      <div>
        <label
          for="display_name"
          class="block text-sm font-medium text-gray-700 dark:text-gray-200 mb-1"
        >
          Display Name <span class="text-red-500">*</span>
        </label>
        <input
          id="display_name"
          v-model="formData.display_name"
          type="text"
          required
          class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
          placeholder="Enter your name"
        />
      </div>

      <div>
        <label
          for="email"
          class="block text-sm font-medium text-gray-700 dark:text-gray-200 mb-1"
        >
          Email <span class="text-red-500">*</span>
        </label>
        <input
          id="email"
          v-model="formData.email"
          type="email"
          required
          class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
          placeholder="Enter your email"
        />
      </div>

      <div>
        <label
          for="currency"
          class="block text-sm font-medium text-gray-700 dark:text-gray-200 mb-1"
        >
          Currency
        </label>
        <select
          id="currency"
          v-model="formData.currency"
          class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
        >
          <option value="USD">USD</option>
          <option value="EUR">EUR</option>
          <option value="GBP">GBP</option>
          <option value="INR">INR</option>
          <option value="JPY">JPY</option>
          <option value="AUD">AUD</option>
        </select>
      </div>

      <div>
        <label
          for="date_format"
          class="block text-sm font-medium text-gray-700 dark:text-gray-200 mb-1"
        >
          Date Format
        </label>
        <select
          id="date_format"
          v-model="formData.date_format"
          class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
        >
          <option value="YYYY-MM-DD">YYYY-MM-DD</option>
          <option value="MM/DD/YYYY">MM/DD/YYYY</option>
          <option value="DD/MM/YYYY">DD/MM/YYYY</option>
        </select>
      </div>

      <div
        v-if="error"
        class="p-3 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-200 rounded-md text-sm"
      >
        {{ error }}
      </div>

      <div class="flex gap-3 justify-end pt-4">
        <button
          type="submit"
          :disabled="loading"
          class="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white rounded-md font-medium transition-colors"
        >
          {{ loading ? "Creating..." : "Create Profile" }}
        </button>
      </div>
    </form>
  </BaseModal>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue";
import BaseModal from "@/components/shared/BaseModal.vue";
import { useProfileStore } from "@/stores/profile";

interface Props {
  open: boolean;
}

interface Emits {
  (e: "close"): void;
  (e: "success"): void;
}

defineProps<Props>();
const emit = defineEmits<Emits>();

const profileStore = useProfileStore();
const loading = ref(false);
const error = ref<string | null>(null);

const formData = reactive({
  display_name: "",
  email: "",
  currency: "USD",
  date_format: "YYYY-MM-DD",
});

function close() {
  emit("close");
}

async function handleSubmit() {
  loading.value = true;
  error.value = null;

  try {
    await profileStore.createProfile({
      display_name: formData.display_name,
      email: formData.email,
      currency: formData.currency,
      date_format: formData.date_format,
    });
    emit("success");
    close();
  } catch (err: any) {
    error.value = err.message || "Failed to create profile";
  } finally {
    loading.value = false;
  }
}
</script>
