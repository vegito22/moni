import type {
  Transaction,
  TransactionInput,
  AssetCategory,
  AssetCategoryInput,
  AssetValueHistoryEntry,
  AnalyticsData,
  RecurringTransactionsData,
  Profile,
  ProfileInput,
} from "@/types";

const BASE_URL = "/api/v1";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.text();
    const errorMsg = error || `HTTP error! status: ${response.status}`;
    const err = new Error(errorMsg);
    (err as any).status = response.status;
    throw err;
  }
  return response.json();
}

export const api = {
  // Analytics
  async getAnalytics(): Promise<AnalyticsData> {
    const response = await fetch(`${BASE_URL}/analytics`);
    return handleResponse<AnalyticsData>(response);
  },

  async getRecurringTransactions(): Promise<RecurringTransactionsData> {
    const response = await fetch(`${BASE_URL}/analytics/recurring`);
    return handleResponse<RecurringTransactionsData>(response);
  },

  // Transactions
  async getTransactions(): Promise<Transaction[]> {
    const response = await fetch(`${BASE_URL}/transactions`);
    return handleResponse<Transaction[]>(response);
  },

  async createTransaction(data: TransactionInput): Promise<Transaction> {
    const response = await fetch(`${BASE_URL}/transactions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    return handleResponse<Transaction>(response);
  },

  async updateTransactionCategory(
    transactionId: number,
    category: string | null
  ): Promise<Transaction> {
    const response = await fetch(
      `${BASE_URL}/transactions/${transactionId}/category`,
      {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ category }),
      }
    );
    return handleResponse<Transaction>(response);
  },

  // Asset Categories
  async getAssetCategories(): Promise<AssetCategory[]> {
    const response = await fetch(`${BASE_URL}/asset_categories`);
    return handleResponse<AssetCategory[]>(response);
  },

  async createAssetCategory(data: AssetCategoryInput): Promise<AssetCategory> {
    const response = await fetch(`${BASE_URL}/asset_categories`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    return handleResponse<AssetCategory>(response);
  },

  async deleteAssetCategory(categoryId: number): Promise<void> {
    const response = await fetch(`${BASE_URL}/asset_categories/${categoryId}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      throw new Error("Failed to delete category");
    }
  },

  async getCategoryValue(categoryId: number): Promise<{ value: number }> {
    const response = await fetch(
      `${BASE_URL}/asset_categories/${categoryId}/value`
    );
    return handleResponse<{ value: number }>(response);
  },

  async setCategoryValue(categoryId: number, value: number): Promise<void> {
    const response = await fetch(
      `${BASE_URL}/asset_categories/${categoryId}/value`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value }),
      }
    );
    if (!response.ok) {
      throw new Error("Failed to set category value");
    }
  },

  async getSubcategoryValue(
    categoryId: number,
    subcategoryId: number
  ): Promise<{ value: number }> {
    const response = await fetch(
      `${BASE_URL}/asset_categories/${categoryId}/subcategories/${subcategoryId}/value`
    );
    return handleResponse<{ value: number }>(response);
  },

  async setSubcategoryValue(
    categoryId: number,
    subcategoryId: number,
    value: number
  ): Promise<void> {
    const response = await fetch(
      `${BASE_URL}/asset_categories/${categoryId}/subcategories/${subcategoryId}/value`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value }),
      }
    );
    if (!response.ok) {
      throw new Error("Failed to set subcategory value");
    }
  },

  async createAssetSubcategory(
    categoryId: number,
    name: string,
    description: string = ""
  ): Promise<void> {
    const response = await fetch(
      `${BASE_URL}/asset_categories/${categoryId}/subcategories/`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, description }),
      }
    );
    if (!response.ok) {
      throw new Error("Failed to create subcategory");
    }
  },

  // Asset Value History
  async getAssetValueHistory(): Promise<AssetValueHistoryEntry[]> {
    const response = await fetch(`${BASE_URL}/asset_value_history`);
    return handleResponse<AssetValueHistoryEntry[]>(response);
  },

  // Assistant
  async sendMessage(message: string): Promise<{ response: string }> {
    const response = await fetch(`${BASE_URL}/assistant`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    return handleResponse<{ response: string }>(response);
  },

  // Statement Upload
  async uploadStatement(
    file: File,
    bank: string
  ): Promise<{ message: string; count: number }> {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("bank", bank);

    const response = await fetch(`${BASE_URL}/statements/upload`, {
      method: "POST",
      body: formData,
    });
    return handleResponse<{ message: string; count: number }>(response);
  },

  // Profile
  async getCurrentProfile(): Promise<Profile> {
    const response = await fetch(`${BASE_URL}/profiles/me`);
    return handleResponse<Profile>(response);
  },

  async createProfile(data: ProfileInput): Promise<Profile> {
    const response = await fetch(`${BASE_URL}/profiles`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    return handleResponse<Profile>(response);
  },

  async getProfile(userId: string): Promise<Profile> {
    const response = await fetch(`${BASE_URL}/profiles/${userId}`);
    return handleResponse<Profile>(response);
  },

  async updateProfile(
    userId: string,
    data: Partial<ProfileInput>
  ): Promise<Profile> {
    const response = await fetch(`${BASE_URL}/profiles/${userId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    return handleResponse<Profile>(response);
  },
};
