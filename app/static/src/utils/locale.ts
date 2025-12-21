/**
 * Locale utilities for formatting dates and amounts
 * Provides localized formatting based on user's locale settings
 */

// Default locale settings (can be overridden by user preferences)
let currentLocale = "en-US";
let currentCurrency = "USD";
let currentDateFormat = "YYYY-MM-DD";

// Supported currencies and their symbols
const currencyMap: Record<string, string> = {
  USD: "USD",
  EUR: "EUR",
  GBP: "GBP",
  INR: "INR",
  JPY: "JPY",
  AUD: "AUD",
  CAD: "CAD",
  CHF: "CHF",
  CNY: "CNY",
  SGD: "SGD",
};

// Get locale code from currency
function getLocaleFromCurrency(currency: string): string {
  const localeMap: Record<string, string> = {
    USD: "en-US",
    EUR: "de-DE",
    GBP: "en-GB",
    INR: "en-IN",
    JPY: "ja-JP",
    AUD: "en-AU",
    CAD: "en-CA",
    CHF: "de-CH",
    CNY: "zh-CN",
    SGD: "en-SG",
  };
  return localeMap[currency] || "en-US";
}

/**
 * Initialize locale settings from localStorage
 */
export function initializeLocale(): void {
  const settings = JSON.parse(localStorage.getItem("userSettings") || "{}");
  if (settings.currency) {
    currentCurrency = settings.currency;
    currentLocale = getLocaleFromCurrency(settings.currency);
  }
  if (settings.dateFormat) {
    currentDateFormat = settings.dateFormat;
  }
}

/**
 * Set the current locale
 */
export function setLocale(locale: string): void {
  currentLocale = locale;
}

/**
 * Set the current currency
 */
export function setCurrency(currency: string): void {
  currentCurrency = currency;
  currentLocale = getLocaleFromCurrency(currency);
}

/**
 * Set the current date format
 */
export function setDateFormat(format: string): void {
  currentDateFormat = format;
}

/**
 * Get current currency
 */
export function getCurrency(): string {
  return currentCurrency;
}

/**
 * Get current date format
 */
export function getDateFormat(): string {
  return currentDateFormat;
}

/**
 * Format amount as localized currency
 * @param amount - The amount to format
 * @param currency - Optional currency override (uses current if not provided)
 * @returns Formatted currency string
 */
export function formatCurrency(amount: number, currency?: string): string {
  const curr = currency || currentCurrency;
  const locale = getLocaleFromCurrency(curr);

  try {
    return new Intl.NumberFormat(locale, {
      style: "currency",
      currency: curr,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(amount || 0);
  } catch (error) {
    // Fallback for unsupported currency
    return `${curr} ${(amount || 0).toFixed(2)}`;
  }
}

/**
 * Format amount as a localized number (without currency)
 * @param amount - The amount to format
 * @returns Formatted number string
 */
export function formatNumber(amount: number): string {
  return new Intl.NumberFormat(currentLocale, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(amount || 0);
}

/**
 * Format date string to localized date
 * @param dateString - ISO date string or Date object
 * @param format - Optional format override (uses current if not provided)
 * @returns Formatted date string
 */
export function formatDate(dateString: string | Date, format?: string): string {
  const date = dateString instanceof Date ? dateString : new Date(dateString);
  const fmt = format || currentDateFormat;
  const locale = currentLocale;

  try {
    switch (fmt) {
      case "DD/MM/YYYY": {
        const day = String(date.getDate()).padStart(2, "0");
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const year = date.getFullYear();
        return `${day}/${month}/${year}`;
      }
      case "MM/DD/YYYY": {
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");
        const year = date.getFullYear();
        return `${month}/${day}/${year}`;
      }
      case "YYYY-MM-DD":
      default: {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");
        return `${year}-${month}-${day}`;
      }
    }
  } catch (error) {
    return dateString instanceof Date
      ? dateString.toISOString().split("T")[0]
      : dateString;
  }
}

/**
 * Format date for display in long format (e.g., "January 15, 2026")
 * @param dateString - ISO date string or Date object
 * @returns Formatted long date string
 */
export function formatDateLong(dateString: string | Date): string {
  const date = dateString instanceof Date ? dateString : new Date(dateString);

  try {
    return new Intl.DateTimeFormat(currentLocale, {
      year: "numeric",
      month: "long",
      day: "numeric",
    }).format(date);
  } catch (error) {
    return formatDate(dateString);
  }
}

/**
 * Format date for display in short format (e.g., "Jan 15")
 * @param dateString - ISO date string or Date object
 * @returns Formatted short date string
 */
export function formatDateShort(dateString: string | Date): string {
  const date = dateString instanceof Date ? dateString : new Date(dateString);

  try {
    return new Intl.DateTimeFormat(currentLocale, {
      month: "short",
      day: "numeric",
    }).format(date);
  } catch (error) {
    return formatDate(dateString);
  }
}

/**
 * Format date for display in time format (e.g., "2:30 PM")
 * @param dateString - ISO date string or Date object
 * @returns Formatted time string
 */
export function formatTime(dateString: string | Date): string {
  const date = dateString instanceof Date ? dateString : new Date(dateString);

  try {
    return new Intl.DateTimeFormat(currentLocale, {
      hour: "numeric",
      minute: "2-digit",
      hour12: true,
    }).format(date);
  } catch (error) {
    const hours = date.getHours();
    const minutes = String(date.getMinutes()).padStart(2, "0");
    const ampm = hours >= 12 ? "PM" : "AM";
    const hour12 = hours % 12 || 12;
    return `${hour12}:${minutes} ${ampm}`;
  }
}

/**
 * Format date and time together
 * @param dateString - ISO date string or Date object
 * @returns Formatted date and time string
 */
export function formatDateTime(dateString: string | Date): string {
  return `${formatDate(dateString)} ${formatTime(dateString)}`;
}

/**
 * Format month name from date
 * @param dateString - ISO date string or Date object
 * @returns Month name (e.g., "January 2026")
 */
export function formatMonth(dateString: string | Date): string {
  const date = dateString instanceof Date ? dateString : new Date(dateString);

  try {
    return new Intl.DateTimeFormat(currentLocale, {
      month: "long",
      year: "numeric",
    }).format(date);
  } catch (error) {
    const months = [
      "January",
      "February",
      "March",
      "April",
      "May",
      "June",
      "July",
      "August",
      "September",
      "October",
      "November",
      "December",
    ];
    return `${months[date.getMonth()]} ${date.getFullYear()}`;
  }
}

/**
 * Format percentage
 * @param value - The percentage value (0-100)
 * @returns Formatted percentage string
 */
export function formatPercentage(value: number): string {
  return new Intl.NumberFormat(currentLocale, {
    style: "percent",
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  }).format(value / 100);
}
