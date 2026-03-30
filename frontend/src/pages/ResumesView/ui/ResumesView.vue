<template>
  <div class="h-full flex flex-col overflow-hidden">
    <div
      class="shrink-0 flex items-center justify-between px-8 py-3 border-b border-neutral-800 bg-neutral-950/90 backdrop-blur-sm sticky top-0 z-10"
    >
      <h1 class="text-lg font-semibold text-neutral-100">Резюме</h1>

      <div class="flex items-center gap-x-3">
        <Button @click="showAddModal = true">
          <PlusIcon :size="15" />
          Добавить вручную
        </Button>

        <Button variant="glow" @click="onSync">
          <RefreshCwIcon :size="15" />
          Синхронизировать с hh.ru
        </Button>
      </div>
    </div>

    <div class="flex-1 overflow-y-auto px-8 py-6">
      <div v-if="isLoading" class="flex items-center justify-center h-full">
        <Loader2Icon :size="28" class="animate-spin text-neutral-600" />
      </div>

      <div
        v-else-if="resumes.length > 0"
        class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"
      >
        <ResumeCard
          v-for="resume in resumes"
          :key="resume.resume_id"
          :resume="resume"
          @click="openResume(resume)"
        />
      </div>

      <div v-else class="flex flex-col items-center justify-center h-full gap-y-3 text-neutral-600">
        <FileTextIcon :size="40" />
        <p class="text-sm">Резюме не добавлены</p>
      </div>
    </div>
  </div>

  <ResumeViewModal
    v-if="selectedResume"
    v-model="showViewModal"
    :resume="selectedResume"
    @save="onSaveResume"
    @delete="onDeleteResume"
  />

  <ResumeAddModal v-model="showAddModal" @add="onAddResume" />
</template>

<script setup lang="ts">
import { FileTextIcon, Loader2Icon, PlusIcon, RefreshCwIcon } from "@lucide/vue";
import { onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import type { Resume } from "@/entities/resume";
import { ResumeCard } from "@/entities/resume";
import { resumesApi } from "@/shared/api/resumes";
import Button from "@/shared/ui/Button.vue";

import ResumeAddModal from "./ResumeAddModal.vue";
import ResumeViewModal from "./ResumeViewModal.vue";

const route = useRoute();
const router = useRouter();

const resumes = ref<Resume[]>([]);
const isLoading = ref(false);
const showViewModal = ref(false);
const showAddModal = ref(false);
const selectedResume = ref<Resume | null>(null);

function tryOpenByRouteParam(id: unknown) {
  if (!id) {
    return;
  }

  const found = resumes.value.find((r) => r.resume_id === id);

  if (found) {
    selectedResume.value = found;
    showViewModal.value = true;
  } else {
    router.replace("/resumes");
  }
}

onMounted(async () => {
  isLoading.value = true;

  try {
    resumes.value = await resumesApi.list();
  } catch (err) {
    console.error("Failed to load resumes:", err);
  } finally {
    isLoading.value = false;
  }

  tryOpenByRouteParam(route.params.resume_id);
});

watch(
  () => route.params.resume_id,
  (id) => tryOpenByRouteParam(id),
);

watch(showViewModal, (open) => {
  if (!open) {
    router.push("/resumes");
  }
});

function openResume(resume: Resume) {
  selectedResume.value = resume;
  router.push(`/resumes/${resume.resume_id}`);
}

function onSaveResume(updated: Resume) {
  const idx = resumes.value.findIndex((r) => r.resume_id === updated.resume_id);

  if (idx !== -1) {
    resumes.value[idx] = updated;
  }

  showViewModal.value = false;
}

function onDeleteResume(deleted: Resume) {
  resumes.value = resumes.value.filter((r) => r.resume_id !== deleted.resume_id);
  showViewModal.value = false;
}

function onAddResume(created: Resume) {
  resumes.value.unshift(created);
}

function onSync() {
  console.log("Sync with hh.ru");
}
</script>
