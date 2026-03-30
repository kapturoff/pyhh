<template>
  <article
    class="bg-neutral-900 border border-neutral-800 rounded-xl overflow-hidden cursor-pointer hover:border-neutral-700 transition-colors group"
    @click="emit('click')"
  >
    <div class="relative h-44 overflow-hidden p-4">
      <p class="text-sm text-neutral-400 leading-relaxed whitespace-pre-wrap">
        {{ resume.content }}
      </p>

      <div
        class="absolute inset-x-0 bottom-0 h-20 bg-linear-to-t from-neutral-900 to-transparent pointer-events-none"
      />
    </div>

    <div class="px-4 py-3 border-t border-neutral-800 flex items-center justify-between gap-x-3">
      <div class="flex items-baseline gap-x-2 min-w-0">
        <span
          class="text-sm font-medium text-neutral-200 truncate group-hover:text-neutral-100 transition-colors"
        >
          {{ resume.name }}
        </span>

        <span
          v-if="resume.matched_vacancies_count != null"
          class="shrink-0 text-xs text-neutral-500"
        >
          {{ resume.matched_vacancies_count }} {{ vacanciesLabel }}
        </span>
      </div>

      <Tag v-if="resume.is_imported">hh.ru</Tag>
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from "vue";

import Tag from "@/shared/ui/Tag.vue";
import type { Resume } from "../model/types";
import pluralizeVacancies from "../utils/pluralizeVacancies";

interface ResumeCardProps {
  resume: Resume;
}

const props = defineProps<ResumeCardProps>();

const emit = defineEmits<{
  click: [];
}>();

const vacanciesLabel = computed(() =>
  pluralizeVacancies(props.resume.matched_vacancies_count ?? 0),
);
</script>
