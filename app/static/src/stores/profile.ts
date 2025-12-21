import { ref, computed } from "vue";
import { defineStore } from "pinia";
import type { Profile, ProfileInput } from "@/types";
import { api } from "@/services/api";

export const useProfileStore = defineStore("profile", () => {
  // State
  const profile = ref<Profile | null>(null);
  const loading = ref(false);
  const error = ref<string | null>(null);

  // Computed
  const isProfileLoaded = computed(() => !!profile.value);

  const isAIConfigured = computed(() => {
    const aiProvider = profile.value?.preferences?.ai_provider;
    return !!(aiProvider?.url && aiProvider?.authorization);
  });

  // Actions
  async function fetchCurrentProfile() {
    loading.value = true;
    error.value = null;
    try {
      profile.value = await api.getCurrentProfile();
    } catch (err: any) {
      if ((err as any).status === 404) {
        error.value = "Profile not found";
      } else {
        error.value = err.message || "Failed to fetch profile";
      }
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function createProfile(data: ProfileInput) {
    loading.value = true;
    error.value = null;
    try {
      profile.value = await api.createProfile(data);
    } catch (err: any) {
      error.value = err.message || "Failed to create profile";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function updateProfile(userId: string, data: Partial<ProfileInput>) {
    loading.value = true;
    error.value = null;
    try {
      profile.value = await api.updateProfile(userId, data);
    } catch (err: any) {
      error.value = err.message || "Failed to update profile";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  function resetProfile() {
    profile.value = null;
    error.value = null;
  }

  return {
    // State
    profile: computed(() => profile.value),
    loading: computed(() => loading.value),
    error: computed(() => error.value),
    isProfileLoaded,
    isAIConfigured,

    // Actions
    fetchCurrentProfile,
    createProfile,
    updateProfile,
    resetProfile,
  };
});
