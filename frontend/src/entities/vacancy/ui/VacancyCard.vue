<template>
  <article
    class="max-w-full bg-neutral-900/50 border border-neutral-800 rounded-xl flex items-start gap-x-4 px-4 py-3.5 cursor-pointer hover:border-neutral-700 transition-colors group"
    @click="emit('click')"
  >
    <ScoreBadge :score="vacancy.score" />

    <div class="flex-1 min-w-0 max-w-full">
      <div class="flex items-center justify-between gap-x-3">
        <h3
          class="text-sm font-medium text-neutral-200 truncate group-hover:text-neutral-100 transition-colors"
          :class="{ 'opacity-50': vacancy.is_archived }"
        >
          {{ vacancy.title }}
        </h3>

        <div class="shrink-0 flex items-center gap-x-1">
          <a
            v-if="hhUrl"
            :href="hhUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="opacity-0 group-hover:opacity-100 transition-opacity p-1 rounded-md text-neutral-600 hover:text-neutral-300 hover:bg-neutral-800"
            title="Открыть на hh.ru"
            @click.stop
          >
            <ExternalLinkIcon :size="16" />
          </a>

          <button
            class="cursor-pointer opacity-0 group-hover:opacity-100 transition-all p-1 rounded-md text-neutral-600 hover:bg-neutral-800"
            :class="vacancy.is_archived ? 'hover:text-emerald-400' : 'hover:text-neutral-300'"
            :title="vacancy.is_archived ? 'Разархивировать' : 'Архивировать'"
            @click.stop="emit('archive', vacancy.vacancy_id)"
          >
            <ArchiveRestoreIcon v-if="vacancy.is_archived" :size="16" />
            <ArchiveIcon v-else :size="16" />
          </button>

          <span
            v-if="vacancy.has_notified"
            class="ml-3 flex items-center gap-x-1.5 text-xs text-neutral-500 mr-1"
          >
            <div class="border-neutral-700 border-r h-4 opacity-0 group-hover:opacity-100 transition-opacity mr-3" />
            <MailCheckIcon :size="15" class="shrink-0 text-neutral-600" />
            Отправлено
          </span>
        </div>
      </div>

      <p class="text-xs text-neutral-500 mt-0.5 truncate max-w-4xl text-wrap overflow-hidden">{{ vacancy.base_info }}</p>

      <div class="flex items-center gap-x-3 mt-2">
        <button
          v-if="relatedResume"
          class="flex items-center gap-x-1 text-xs text-emerald-600 hover:text-emerald-400 transition-colors"
          @click.stop="emit('view-resume', relatedResume.resume_id)"
        >
          <FileTextIcon :size="12" />
          {{ relatedResume.name }}
          <ArrowRightIcon :size="11" />
        </button>

        <span
          v-if="vacancy.matched_phrases_count != null"
          class="text-xs text-neutral-600"
        >
          {{ vacancy.matched_phrases_count }}
          {{ pluralizeMatches(vacancy.matched_phrases_count) }}
        </span>

        <span
          v-if="vacancy.correlation_score != null"
          class="text-xs text-neutral-600"
        >
          · {{ vacancy.correlation_score }}%
        </span>
      </div>
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from "vue";
import {
  ArchiveIcon,
  ArchiveRestoreIcon,
  ArrowRightIcon,
  ExternalLinkIcon,
  FileTextIcon,
  MailCheckIcon,
} from "@lucide/vue";

import ScoreBadge from "@/shared/ui/ScoreBadge.vue";
import type { Resume } from "@/entities/resume";

import { pluralizeMatches, type Vacancy } from "../model/types";

interface VacancyCardProps {
  vacancy: Vacancy;
  relatedResume?: Resume | null;
}

const props = defineProps<VacancyCardProps>();

const emit = defineEmits<{
  click: [];
  "view-resume": [resumeId: string];
  archive: [vacancyId: string];
}>();

const hhUrl = computed(() => {
  const id = props.vacancy.vacancy_id;

  return /^\d+$/.test(id) ? `https://hh.ru/vacancy/${id}` : null;
});
</script>
