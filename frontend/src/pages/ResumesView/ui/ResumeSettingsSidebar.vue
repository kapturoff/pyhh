<template>
  <aside class="w-md shrink-0 border-l border-neutral-800 flex flex-col">
    <div class="flex-1 overflow-y-auto px-5 py-5 flex flex-col gap-y-5">
      <div class="border-b border-neutral-800 pb-3">
        <h3 class="text-sm font-semibold text-neutral-100">Настройки резюме</h3>
      </div>

      <FormField label="Опыт работы" description="Требуемый опыт работы для фильтрации вакансий.">
        <Select v-model="localSettings.experience">
          <option value="Нет опыта">Нет опыта</option>
          <option value="От 1 до 3 лет">От 1 до 3 лет</option>
          <option value="От 3 до 6 лет">От 3 до 6 лет</option>
          <option value="Более 6 лет">Более 6 лет</option>
        </Select>
      </FormField>

      <FormField label="Формат работы" description="Допустимые форматы работы для этого резюме.">
        <div class="flex flex-col gap-y-2 mt-0.5">
          <Checkbox
            v-for="option in workTypeOptions"
            :key="option"
            :model-value="localSettings.work_type.includes(option)"
            @update:model-value="toggleWorkType(option, $event)"
          >
            {{ option }}
          </Checkbox>
        </div>
      </FormField>

      <FormField
        label="Поиск"
        description="Искать вакансии, соответствующие этому резюме, на hh.ru. Недоступно для резюме, добавленных вручную."
      >
        <Checkbox class="mt-1" v-model="localUsedInVacancySearch" :disabled="!isImported">
          Использовать в поиске вакансий
        </Checkbox>
      </FormField>
    </div>

    <div class="shrink-0 px-5 py-4 flex items-center justify-end gap-x-3">
      <Button variant="delete" @click="emit('delete')">
        <Trash2Icon :size="15" />
        Удалить
      </Button>

      <Button
        variant="glow"
        :disabled="isSaving"
        :class="isSaving ? 'opacity-60 pointer-events-none' : ''"
        class="flex justify-center"
        @click="emit('save')"
      >
        <Transition name="btn-blur" mode="out-in">
          <span v-if="!isSaving" class="flex items-center gap-x-1.5">
            <SaveIcon :size="15" />
            Сохранить
          </span>

          <span v-else class="flex items-center gap-x-1.5">
            <Loader2Icon :size="15" class="animate-spin" />
            Сохраняем...
          </span>
        </Transition>
      </Button>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { Loader2Icon, SaveIcon, Trash2Icon } from "@lucide/vue";

import Button from "@/shared/ui/Button.vue";
import Checkbox from "@/shared/ui/Checkbox.vue";
import FormField from "@/shared/ui/FormField.vue";
import Select from "@/shared/ui/Select.vue";

import type { ResumeSettings } from "@/entities/resume";

interface SidebarProps {
  settings: ResumeSettings;
  usedInVacancySearch: boolean;
  isImported: boolean;
  isSaving?: boolean;
}

const props = withDefaults(defineProps<SidebarProps>(), {
  isSaving: false,
});

const emit = defineEmits<{
  "update:settings": [value: ResumeSettings];
  "update:usedInVacancySearch": [value: boolean];
  save: [];
  delete: [];
}>();

const workTypeOptions = ["Удалённо", "В офисе", "Гибрид", "Частичная занятость"];

const localSettings = ref<ResumeSettings>({
  ...props.settings,
  work_type: [...props.settings.work_type],
});

const localUsedInVacancySearch = ref(props.usedInVacancySearch);

watch(
  () => props.settings,
  (val) => {
    if (JSON.stringify(val) !== JSON.stringify(localSettings.value)) {
      localSettings.value = { ...val, work_type: [...val.work_type] };
    }
  },
  { deep: true },
);

watch(
  () => props.usedInVacancySearch,
  (val) => {
    localUsedInVacancySearch.value = val;
  },
);

watch(localSettings, (val) => emit("update:settings", { ...val, work_type: [...val.work_type] }), {
  deep: true,
});

watch(localUsedInVacancySearch, (val) => emit("update:usedInVacancySearch", val));

function toggleWorkType(option: string, checked: boolean) {
  const types = [...localSettings.value.work_type];

  if (checked) {
    if (!types.includes(option)) {
      types.push(option);
    }
  } else {
    const idx = types.indexOf(option);

    if (idx > -1) {
      types.splice(idx, 1);
    }
  }

  localSettings.value = { ...localSettings.value, work_type: types };
}
</script>

<style scoped>
.btn-blur-enter-active,
.btn-blur-leave-active {
  transition:
    opacity 0.15s ease,
    filter 0.15s ease;
}

.btn-blur-enter-from,
.btn-blur-leave-to {
  opacity: 0;
  filter: blur(6px);
}
</style>
