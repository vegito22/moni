<script setup lang="ts">
import { onMounted, ref } from "vue";
import MainLayout from "./components/layout/MainLayout.vue";
import ProfileCreationModal from "./components/profile/ProfileCreationModal.vue";
import { useAppStore } from "./stores/app";
import { useProfileStore } from "./stores/profile";
import { useAnalyticsStore } from "./stores/analytics";

const appStore = useAppStore();
const profileStore = useProfileStore();
const analyticsStore = useAnalyticsStore();

const showProfileModal = ref(false);
const appReady = ref(false);

onMounted(async () => {
  appStore.initTheme();

  try {
    // Try to fetch the current profile
    await profileStore.fetchCurrentProfile();
  } catch (err: any) {
    // If profile doesn't exist (404), show the creation modal
    if ((err as any).status === 404) {
      showProfileModal.value = true;
      return;
    }
    // For other errors, show a toast and continue
    appStore.showToast("Failed to load profile", "error");
  }

  // Once profile is loaded, load analytics
  await analyticsStore.fetchAnalytics();
  appReady.value = true;
});

async function handleProfileCreated() {
  showProfileModal.value = false;
  await analyticsStore.fetchAnalytics();
  appReady.value = true;
}
</script>

<template>
  <div>
    <!-- Profile Creation Modal -->
    <ProfileCreationModal
      :open="showProfileModal"
      @success="handleProfileCreated"
      @close="() => {}"
    />

    <!-- Main App (only show when profile is loaded) -->
    <MainLayout v-if="!showProfileModal && appReady">
      <RouterView />
    </MainLayout>
  </div>
</template>
