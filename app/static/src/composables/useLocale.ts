/**
 * Composable for using localization utilities in Vue components
 */
import { ref } from "vue";
import {
  initializeLocale,
  setLocale,
  setCurrency,
  setDateFormat,
  getCurrency,
  getDateFormat,
  formatCurrency,
  formatNumber,
  formatDate,
  formatDateLong,
  formatDateShort,
  formatTime,
  formatDateTime,
  formatMonth,
  formatPercentage,
} from "@/utils/locale";

// Initialize on first use
let isInitialized = false;

export function useLocale() {
  if (!isInitialized) {
    initializeLocale();
    isInitialized = true;
  }

  // Reactive state for current settings
  const currency = ref(getCurrency());
  const dateFormat = ref(getDateFormat());

  // Methods to update settings
  const updateCurrency = (newCurrency: string) => {
    setCurrency(newCurrency);
    currency.value = newCurrency;
  };

  const updateDateFormat = (newFormat: string) => {
    setDateFormat(newFormat);
    dateFormat.value = newFormat;
  };

  const updateLocale = (newLocale: string) => {
    setLocale(newLocale);
  };

  return {
    // State
    currency,
    dateFormat,

    // Methods
    updateCurrency,
    updateDateFormat,
    updateLocale,

    // Formatting functions
    formatCurrency,
    formatNumber,
    formatDate,
    formatDateLong,
    formatDateShort,
    formatTime,
    formatDateTime,
    formatMonth,
    formatPercentage,
  };
}
