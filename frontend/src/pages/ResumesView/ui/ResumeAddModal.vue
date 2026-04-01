<template>
  <Modal v-model="isOpen" container-class="w-full max-w-7xl h-[85vh]">
    <div
      class="shrink-0 flex items-center gap-x-4 px-6 py-3 border-b border-neutral-800 bg-neutral-900 backdrop-blur-sm"
    >
      <Input v-model="name" placeholder="Название резюме" class="flex-1" />

      <button
        class="shrink-0 text-neutral-500 hover:text-neutral-200 transition-colors cursor-pointer p-1.5 rounded-lg hover:bg-neutral-800/60"
        @click="isOpen = false"
      >
        <XIcon :size="18" />
      </button>
    </div>

    <div class="flex flex-1 overflow-hidden min-h-0">
      <div class="flex-1 overflow-y-auto px-6 py-6 max-h-full">
        <Textarea
          v-model="content"
          class="w-full h-[calc(100%-1rem)] min-h-80"
          placeholder="Введите текст резюме..."
          rows="20"
        />
      </div>

      <ResumeSettingsSidebar
        :settings="settings"
        :used-in-vacancy-search="false"
        :is-imported="false"
        :is-saving="isSaving"
        @update:settings="settings = $event"
        @save="onSave"
      />
    </div>
  </Modal>
</template>

<script setup lang="ts">
import { XIcon } from "@lucide/vue";
import { ref, watch } from "vue";

import type { Resume, ResumeSettings } from "@/entities/resume";
import { resumesApi } from "@/shared/api/resumes";
import Input from "@/shared/ui/Input.vue";
import Modal from "@/shared/ui/Modal.vue";
import Textarea from "@/shared/ui/Textarea.vue";

import ResumeSettingsSidebar from "./ResumeSettingsSidebar.vue";

interface AddModalProps {
  modelValue: boolean;
}

const props = defineProps<AddModalProps>();

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
  add: [resume: Resume];
}>();

const isOpen = ref(props.modelValue);
const name = ref("");
const content = ref("");
const settings = ref<ResumeSettings>({ experience: "Нет опыта", work_type: [] });
const isSaving = ref(false);

watch(
  () => props.modelValue,
  (val) => {
    isOpen.value = val;
  },
);

watch(isOpen, (val) => emit("update:modelValue", val));

async function onSave() {
  if (!name.value.trim()) {
    return;
  }

  isSaving.value = true;

  try {
    const created = await resumesApi.create({
      name: name.value.trim(),
      content: content.value,
      settings: { ...settings.value, work_type: [...settings.value.work_type] },
      is_imported: false,
      used_in_vacancy_search: false,
    });

    emit("add", created);

    name.value = "";
    content.value = "";
    settings.value = { experience: "Нет опыта", work_type: [] };
    isOpen.value = false;
  } catch (err) {
    console.error("Failed to create resume:", err);
  } finally {
    isSaving.value = false;
  }
}
</script>
