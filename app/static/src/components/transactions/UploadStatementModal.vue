<script setup lang="ts">
import { ref } from 'vue'
import BaseModal from '@/components/shared/BaseModal.vue'
import { api } from '@/services/api'
import { useToast } from '@/composables/useToast'

defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  close: []
  uploaded: [count: number]
}>()

const toast = useToast()

// State
const selectedFile = ref<File | null>(null)
const selectedBank = ref('')
const isDragging = ref(false)
const uploading = ref(false)
const error = ref<string | null>(null)

// Supported banks
const supportedBanks = [
  { value: 'Bank of America', label: 'Bank of America' },
  { value: 'Chase', label: 'Chase' },
  { value: 'Citibank', label: 'Citibank' },
  { value: 'Discover', label: 'Discover' },
  { value: 'Amex', label: 'American Express' },
  { value: 'Capital One', label: 'Capital One' }
]

function handleFileSelect(event: Event) {
  const input = event.target as HTMLInputElement
  if (input.files && input.files.length > 0) {
    selectFile(input.files[0])
  }
}

function handleDrop(event: DragEvent) {
  isDragging.value = false
  if (event.dataTransfer?.files && event.dataTransfer.files.length > 0) {
    selectFile(event.dataTransfer.files[0])
  }
}

function selectFile(file: File) {
  error.value = null

  // Validate file type
  if (!file.name.endsWith('.csv')) {
    error.value = 'Please select a CSV file'
    return
  }

  selectedFile.value = file
}

function clearFile() {
  selectedFile.value = null
  selectedBank.value = ''
  error.value = null
}

async function uploadFile() {
  if (!selectedFile.value) return

  uploading.value = true
  error.value = null

  try {
    const result = await api.uploadStatement(selectedFile.value, selectedBank.value)
    toast.success(`Successfully imported ${result.count} transactions`)
    emit('uploaded', result.count)
    closeModal()
  } catch (err: any) {
    error.value = err.message || 'Failed to upload statement'
    toast.error(error.value || '')
  } finally {
    uploading.value = false
  }
}

function closeModal() {
  selectedFile.value = null
  selectedBank.value = ''
  error.value = null
  emit('close')
}
</script>

<template>
  <BaseModal :open="open" title="Upload Bank Statement" size="md" @close="closeModal">
    <div class="space-y-4">
      <!-- Drop Zone -->
      <div
        @dragover.prevent="isDragging = true"
        @dragleave.prevent="isDragging = false"
        @drop.prevent="handleDrop"
        :class="[
          'relative border-2 border-dashed rounded-lg p-8 text-center transition-colors',
          isDragging
            ? 'border-purple-500 bg-purple-50 dark:bg-purple-900/20'
            : 'border-gray-300 dark:border-slate-600 hover:border-purple-400 dark:hover:border-purple-500'
        ]"
      >
        <input
          type="file"
          accept=".csv"
          @change="handleFileSelect"
          class="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        />

        <div v-if="!selectedFile">
          <svg
            class="mx-auto h-12 w-12 text-gray-400 dark:text-gray-500"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
          <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">
            <span class="font-semibold text-purple-600 dark:text-purple-400">Click to upload</span>
            or drag and drop
          </p>
          <p class="mt-1 text-xs text-gray-500 dark:text-gray-500">
            CSV files only
          </p>
        </div>

        <!-- Selected File Display -->
        <div v-else class="flex items-center justify-center gap-3">
          <svg
            class="h-8 w-8 text-green-500"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          <div class="text-left">
            <p class="text-sm font-medium text-gray-900 dark:text-gray-100">
              {{ selectedFile.name }}
            </p>
            <p class="text-xs text-gray-500 dark:text-gray-400">
              {{ (selectedFile.size / 1024).toFixed(1) }} KB
            </p>
          </div>
          <button
            @click.stop="clearFile"
            class="p-1 text-gray-400 hover:text-red-500 transition-colors"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Error Message -->
      <div
        v-if="error"
        class="p-3 bg-red-50 dark:bg-red-900/20 text-red-800 dark:text-red-200 rounded-lg text-sm"
      >
        {{ error }}
      </div>

      <!-- Bank Selection Dropdown -->
      <div>
        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Select Your Bank
        </label>
        <select
          v-model="selectedBank"
          class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-purple-500 focus:border-transparent"
        >
          <option value="" disabled>Choose a bank...</option>
          <option
            v-for="bank in supportedBanks"
            :key="bank.value"
            :value="bank.value"
          >
            {{ bank.label }}
          </option>
        </select>
        <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">
          Select the bank that issued this statement
        </p>
      </div>
    </div>

    <template #footer>
      <div class="flex justify-end gap-3">
        <button
          @click="closeModal"
          class="px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-600 rounded-lg transition-colors"
        >
          Cancel
        </button>
        <button
          @click="uploadFile"
          :disabled="!selectedFile || !selectedBank || uploading"
          class="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
        >
          <svg
            v-if="uploading"
            class="w-4 h-4 animate-spin"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
          </svg>
          {{ uploading ? 'Uploading...' : 'Upload' }}
        </button>
      </div>
    </template>
  </BaseModal>
</template>
