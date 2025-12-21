// Transaction types
export interface Transaction {
  id: number;
  date: string;
  category: string;
  amount: number;
  description: string;
}

export interface TransactionInput {
  date: string;
  category: string;
  amount: number;
  description: string;
}

// Asset types
export interface AssetSubcategory {
  id: number;
  name: string;
  value: number;
}

export interface AssetCategory {
  id: number;
  name: string;
  description?: string;
  subcategories: AssetSubcategory[];
  value?: number;
  totalValue?: number;
}

export interface AssetCategoryInput {
  name: string;
  description?: string;
}

// Asset value history types
export interface AssetValueHistoryEntry {
  id: number;
  total_value: number;
  captured_at: string;
}

// Analytics types
export interface AnalyticsData {
  total_transactions: number;
  total_expense: number;
  last_month_expense: number;
  last_month_trend: number;
  avg_monthly_expenses: number;
  avg_last_3_month_expenses: number;
  monthly_totals_by_category: Record<string, Record<string, number>>;
  category_breakdown: Record<string, number>;
  monthly_budget: number | null;
  monthly_income: number | null;
  fixed_monthly_expenses: number | null;
}

// Recurring transaction types
export interface RecurringTransaction {
  merchant: string;
  normalized_name: string;
  category: string;
  frequency: string;
  average_amount: number;
  last_amount: number;
  occurrence_count: number;
  last_charge_date: string;
  next_expected_date: string;
  estimated_monthly_cost: number;
  estimated_annual_cost: number;
  confidence: number;
}

export interface RecurringTransactionsData {
  recurring_transactions: RecurringTransaction[];
  summary: {
    total_monthly_cost: number;
    total_annual_cost: number;
    subscription_count: number;
  };
}

// Filter types
export interface FilterState {
  search: string;
  category: string;
  month: string;
}

// Toast types
export type ToastType = "success" | "error" | "info";

export interface Toast {
  id: number;
  message: string;
  type: ToastType;
}

// Assistant types
export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
  isStreaming?: boolean;
  isError?: boolean;
}

// Navigation types
export interface NavItem {
  path: string;
  name: string;
  label: string;
  icon: string;
}

// AI Provider types
export interface AIProviderConfig {
  url?: string;
  model?: string;
  authorization?: string;
}

// Financial Settings types
export interface FinancialSettings {
  monthly_budget?: number | null;
  monthly_income?: number | null;
  fixed_monthly_expenses?: number | null;
}

// Profile Preferences types
export interface ProfilePreferences {
  ai_provider?: AIProviderConfig;
  financial?: FinancialSettings;
  currency?: string;
  date_format?: string;
  [key: string]: any;
}

// Profile types
export interface Profile {
  user_id: string;
  display_name: string;
  email: string;
  currency: string;
  date_format: string;
  preferences?: ProfilePreferences;
  created_at: string;
  updated_at: string;
}

export interface ProfileInput {
  display_name?: string;
  email?: string;
  currency?: string;
  date_format?: string;
  preferences?: ProfilePreferences;
}
