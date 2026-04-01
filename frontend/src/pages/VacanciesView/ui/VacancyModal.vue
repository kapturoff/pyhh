<template>
  <Modal v-model="isOpen" container-class="w-full max-w-6xl h-[88vh]">
    <div
      class="shrink-0 flex items-start gap-x-4 px-6 py-4 border-b border-neutral-800 bg-neutral-950/90 backdrop-blur-sm"
    >
      <ScoreBadge :score="vacancy.score" />

      <div class="flex-1 min-w-0">
        <div class="flex items-center justify-between gap-x-3">
          <h2 class="text-base font-semibold text-neutral-100 truncate">
            {{ vacancy.title }}
          </h2>

          <div class="shrink-0 flex items-center gap-x-3">
            <span
              v-if="vacancy.has_notified"
              class="flex items-center gap-x-1.5 text-xs text-neutral-500"
            >
              <MailCheckIcon :size="13" />
              Отправлено в Telegram
            </span>

            <a
              v-if="hhUrl"
              :href="hhUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="text-neutral-500 hover:text-neutral-200 transition-colors cursor-pointer p-1.5 rounded-lg hover:bg-neutral-800/60"
              title="Открыть на hh.ru"
            >
              <ExternalLinkIcon :size="16" />
            </a>

            <button
              class="text-neutral-500 hover:text-neutral-200 transition-colors cursor-pointer p-1.5 rounded-lg hover:bg-neutral-800/60"
              @click="isOpen = false"
            >
              <XIcon :size="18" />
            </button>
          </div>
        </div>

        <p class="text-xs text-neutral-500 max-w-4xl text-nowrap truncate overflow-hidden mt-0.5">{{ vacancy.base_info }}</p>
      </div>
    </div>

    <div class="flex flex-1 overflow-hidden min-h-0">
      <div class="flex-1 overflow-y-auto px-6 py-6">
        <p class="text-sm text-neutral-300 leading-relaxed whitespace-pre-wrap">
          {{ vacancy.content }}
        </p>
      </div>

      <aside v-if="hasSidebarContent" class="w-80 shrink-0 border-l border-neutral-800 flex flex-col overflow-y-auto">
        <div class="flex flex-col gap-y-6 px-5 py-5">
          <div v-if="vacancy.pros?.length || vacancy.cons?.length" class="flex flex-col gap-y-4">
            <div v-if="vacancy.pros?.length">
              <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2">Плюсы</p>

              <ul class="flex flex-col gap-y-1.5">
                <li
                  v-for="(pro, i) in vacancy.pros"
                  :key="i"
                  class="flex items-start gap-x-2 text-sm text-neutral-300"
                >
                  <CheckIcon class="size-3.5 text-emerald-500 mt-0.5 shrink-0" :size="14" />
                  <span>{{ pro }}</span>
                </li>
              </ul>
            </div>

            <div v-if="vacancy.cons?.length">
              <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2">Минусы</p>

              <ul class="flex flex-col gap-y-1.5">
                <li
                  v-for="(con, i) in vacancy.cons"
                  :key="i"
                  class="flex items-start gap-x-2 text-sm text-neutral-300"
                >
                  <XIcon class="size-3.5 text-red-500 mt-0.5 shrink-0" :size="14" />
                  <span>{{ con }}</span>
                </li>
              </ul>
            </div>
          </div>

          <div
            v-if="vacancy.matched_phrases_count != null"
            class="border-t border-neutral-800/60 pt-5"
          >
            <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2">Совпадений с резюме</p>

            <div class="flex items-baseline gap-x-3">
              <p class="text-2xl font-bold text-neutral-200 tabular-nums">
                {{ vacancy.matched_phrases_count }}
                <span class="text-sm font-normal text-neutral-500 ml-1">
                  {{ pluralizeMatches(vacancy.matched_phrases_count) }}
                </span>
              </p>

              <span
                v-if="vacancy.correlation_score != null"
                class="text-lg font-semibold text-neutral-400 tabular-nums"
              >
                {{ vacancy.correlation_score }}%
              </span>
            </div>
          </div>

          <div v-if="vacancy.keywords_to_add?.length" class="border-t border-neutral-800/60 pt-5">
            <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2.5">Добавить в резюме</p>

            <div class="flex flex-wrap gap-1.5">
              <Tag v-for="kw in vacancy.keywords_to_add" :key="kw" variant="neutral">
                {{ kw }}
              </Tag>
            </div>
          </div>

          <div
            v-if="vacancy.experience_examples_to_add?.length"
            class="border-t border-neutral-800/60 pt-5"
          >
            <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2.5">Примеры из опыта</p>

            <ul class="flex flex-col gap-y-2.5">
              <li
                v-for="(ex, i) in vacancy.experience_examples_to_add"
                :key="i"
                class="text-sm text-neutral-400 leading-relaxed flex items-start gap-x-2"
              >
                <span class="text-neutral-600 shrink-0 tabular-nums mt-px">{{ i + 1 }}.</span>
                <span>{{ ex }}</span>
              </li>
            </ul>
          </div>

          <div v-if="relatedResume" class="border-t border-neutral-800/60 pt-5">
            <p class="text-xs uppercase tracking-wide text-neutral-600 mb-2.5">Резюме</p>

            <Button
              class="w-full flex justify-center text-sm"
              @click="emit('view-resume', relatedResume.resume_id)"
            >
              <FileTextIcon :size="14" class="shrink-0" />
              <span
                :title="relatedResume.name"
                class="block truncate max-w-full text-nowrap overflow-hidden"
              >
                {{ relatedResume.name }}
              </span>
              <ArrowRightIcon :size="13" class="ml-auto shrink-0" />
            </Button>
          </div>
        </div>
      </aside>
    </div>
  </Modal>
</template>

<script setup lang="ts">
import {
  ArrowRightIcon,
  CheckIcon,
  ExternalLinkIcon,
  FileTextIcon,
  MailCheckIcon,
  XIcon,
} from "@lucide/vue";
import { computed, ref, watch } from "vue";

import type { Resume } from "@/entities/resume";
import { pluralizeMatches, type Vacancy } from "@/entities/vacancy";
import Button from "@/shared/ui/Button.vue";
import Modal from "@/shared/ui/Modal.vue";
import ScoreBadge from "@/shared/ui/ScoreBadge.vue";
import Tag from "@/shared/ui/Tag.vue";

interface VacancyModalProps {
  modelValue: boolean;
  vacancy: Vacancy;
  relatedResume?: Resume | null;
}

const props = defineProps<VacancyModalProps>();

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
  "view-resume": [resumeId: string];
}>();

const isOpen = ref(props.modelValue);

const hasSidebarContent = computed(() => {
  const v = props.vacancy;

  return (
    v.pros?.length ||
    v.cons?.length ||
    v.matched_phrases_count != null ||
    v.keywords_to_add?.length ||
    v.experience_examples_to_add?.length ||
    props.relatedResume
  );
});

const hhUrl = computed(() => {
  const id = props.vacancy.vacancy_id;

  if (/^\d+$/.test(id)) {
    return `https://hh.ru/vacancy/${id}`;
  }

  return null;
});

watch(
  () => props.modelValue,
  (val) => {
    isOpen.value = val;
  },
);

watch(isOpen, (val) => emit("update:modelValue", val));
</script>
