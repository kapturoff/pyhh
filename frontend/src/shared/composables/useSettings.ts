import { ref } from "vue";

import { settingsApi } from "@/shared/api/settings";

const minScore = ref<number | null>(null);
let fetchPromise: Promise<void> | null = null;

function ensureLoaded() {
  if (fetchPromise) {
    return fetchPromise;
  }

  fetchPromise = settingsApi
    .get()
    .then((s) => {
      minScore.value = s.hh.min_score ?? null;
    })
    .catch(() => {
      fetchPromise = null;
    });

  return fetchPromise;
}

export function useSettings() {
  ensureLoaded();

  return { minScore };
}
