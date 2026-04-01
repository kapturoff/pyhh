<template>
  <Modal v-model="isOpen" container-class="w-full max-w-7xl h-[85vh]">
    <div
      class="shrink-0 flex items-center justify-between px-6 py-4 border-b border-neutral-800 bg-neutral-900/90 backdrop-blur-sm"
    >
      <h2 class="text-base font-semibold text-neutral-100 truncate pr-4">
        {{ resume.name }}

        <span
          v-if="resume.matched_vacancies_count != null"
          class="shrink-0 text-xs text-neutral-500 ml-2"
        >
          {{ resume.matched_vacancies_count }}
          {{ pluralizeVacancies(resume.matched_vacancies_count) }}
        </span>
      </h2>

      <button
        class="shrink-0 text-neutral-500 hover:text-neutral-200 transition-colors cursor-pointer p-1.5 rounded-lg hover:bg-neutral-800/60"
        @click="isOpen = false"
      >
        <XIcon :size="18" />
      </button>
    </div>

    <div class="flex flex-1 overflow-hidden min-h-0">
      <div class="flex-1 overflow-y-auto px-6 py-6">
        <p class="text-sm text-neutral-300 leading-relaxed whitespace-pre-wrap">
          {{ resume.content }}
        </p>
      </div>

      <ResumeSettingsSidebar
        :settings="localSettings"
        :used-in-vacancy-search="localUsedInVacancySearch"
        :is-imported="resume.is_imported"
        :is-saving="isSaving"
        @update:settings="localSettings = $event"
        @update:used-in-vacancy-search="localUsedInVacancySearch = $event"
        @save="onSave"
        @delete="onDelete"
      />
    </div>
  </Modal>
</template>

<script setup lang="ts">
import { XIcon } from "@lucide/vue";
import { ref, watch } from "vue";

import { pluralizeVacancies, type Resume, type ResumeSettings } from "@/entities/resume";
import { resumesApi } from "@/shared/api/resumes";
import Modal from "@/shared/ui/Modal.vue";

import ResumeSettingsSidebar from "./ResumeSettingsSidebar.vue";

interface ViewModalProps {
  modelValue: boolean;
  resume: Resume;
}

const props = defineProps<ViewModalProps>();

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
  save: [resume: Resume];
  delete: [resume: Resume];
}>();

const isOpen = ref(props.modelValue);

const localSettings = ref<ResumeSettings>({
  ...props.resume.settings,
  work_type: [...props.resume.settings.work_type],
});

const localUsedInVacancySearch = ref(props.resume.used_in_vacancy_search);
const isSaving = ref(false);

watch(
  () => props.modelValue,
  (val) => {
    isOpen.value = val;
  },
);

watch(isOpen, (val) => emit("update:modelValue", val));

watch(
  () => props.resume,
  (resume) => {
    localSettings.value = { ...resume.settings, work_type: [...resume.settings.work_type] };
    localUsedInVacancySearch.value = resume.used_in_vacancy_search;
  },
  { deep: true },
);

async function onSave() {
  isSaving.value = true;

  try {
    const updated = await resumesApi.update(props.resume.resume_id, {
      settings: { ...localSettings.value, work_type: [...localSettings.value.work_type] },
      used_in_vacancy_search: localUsedInVacancySearch.value,
    });

    emit("save", updated);
  } catch (err) {
    console.error("Failed to save resume:", err);
  } finally {
    isSaving.value = false;
  }
}

async function onDelete() {
  isSaving.value = true;

  try {
    await resumesApi.delete(props.resume.resume_id);
    emit("delete", props.resume);
    isOpen.value = false;
  } catch (err) {
    console.error("Failed to delete resume:", err);
  } finally {
    isSaving.value = false;
  }
}
</script>
