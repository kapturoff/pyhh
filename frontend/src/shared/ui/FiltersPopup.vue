<template>
  <div class="relative" ref="containerRef">
    <button
      class="flex items-center gap-x-1.5 text-sm text-neutral-400 hover:text-neutral-100 bg-neutral-900 border border-neutral-800 px-3 py-1.5 rounded-lg transition-colors cursor-pointer hover:border-neutral-700"
      :class="{ 'border-neutral-700 text-neutral-200': isOpen }"
      @click="isOpen = !isOpen"
    >
      <SlidersHorizontalIcon :size="14" />
      Фильтры
      <span v-if="hasActiveFilters" class="size-1.5 rounded-full bg-emerald-500 ml-0.5" />
    </button>

    <Transition
      enter-active-class="transition-all duration-150 ease-out"
      enter-from-class="opacity-0 scale-95 translate-y-1"
      enter-to-class="opacity-100 scale-100 translate-y-0"
      leave-active-class="transition-all duration-100 ease-in"
      leave-from-class="opacity-100 scale-100 translate-y-0"
      leave-to-class="opacity-0 scale-95 translate-y-1"
    >
      <div
        v-if="isOpen"
        class="absolute right-0 top-full mt-2 w-72 bg-neutral-900 border border-neutral-800 rounded-xl shadow-2xl shadow-black/50 z-50 origin-top-right"
      >
        <div class="flex flex-col gap-y-4 p-4">
          <div class="flex flex-col gap-y-1.5">
            <span class="text-xs uppercase tracking-wide text-neutral-600">Резюме</span>

            <Select
              :model-value="resumeFilter"
              class="w-full"
              @update:model-value="emit('update:resumeFilter', $event)"
            >
              <option value="">Все вакансии</option>
              <option
                v-for="resume in resumes"
                :key="resume.resume_id"
                :value="resume.resume_id"
              >
                {{ resume.name }}
              </option>
            </Select>
          </div>

          <div class="flex flex-col gap-y-1.5">
            <span class="text-xs uppercase tracking-wide text-neutral-600">Сортировка</span>

            <Select
              :model-value="sortBy"
              class="w-full"
              @update:model-value="emit('update:sortBy', $event)"
            >
              <option value="score">По оценке ИИ</option>
              <option value="matches">По совпадениям</option>
            </Select>
          </div>

          <div class="border-t border-neutral-800 pt-3 flex flex-col gap-y-3">
            <Checkbox
              :model-value="onlyWithScore"
              @update:model-value="emit('update:onlyWithScore', $event)"
            >
              Только с оценкой
            </Checkbox>

            <Checkbox
              :model-value="onlyWithMatches"
              @update:model-value="emit('update:onlyWithMatches', $event)"
            >
              Только с совпадениями
            </Checkbox>

            <Checkbox
              :model-value="onlyWithResume"
              @update:model-value="emit('update:onlyWithResume', $event)"
            >
              Только с привязанным резюме
            </Checkbox>

            <Checkbox
              :model-value="showArchived"
              @update:model-value="emit('update:showArchived', $event)"
            >
              Показывать архивированные
            </Checkbox>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { SlidersHorizontalIcon } from "@lucide/vue";

import type { Resume } from "@/entities/resume";

import Checkbox from "./Checkbox.vue";
import Select from "./Select.vue";

interface FiltersPopupProps {
  resumes: Resume[];
  resumeFilter: string;
  sortBy: string;
  onlyWithScore: boolean;
  onlyWithMatches: boolean;
  onlyWithResume: boolean;
  showArchived: boolean;
}

const props = defineProps<FiltersPopupProps>();

const emit = defineEmits<{
  "update:resumeFilter": [value: string];
  "update:sortBy": [value: string];
  "update:onlyWithScore": [value: boolean];
  "update:onlyWithMatches": [value: boolean];
  "update:onlyWithResume": [value: boolean];
  "update:showArchived": [value: boolean];
}>();

const isOpen = ref(false);
const containerRef = ref<HTMLElement | null>(null);

const hasActiveFilters = computed(
  () =>
    props.resumeFilter !== "" ||
    props.onlyWithScore ||
    props.onlyWithMatches ||
    props.onlyWithResume ||
    props.showArchived,
);

function onClickOutside(event: MouseEvent) {
  if (containerRef.value && !containerRef.value.contains(event.target as Node)) {
    isOpen.value = false;
  }
}

onMounted(() => document.addEventListener("mousedown", onClickOutside));
onBeforeUnmount(() => document.removeEventListener("mousedown", onClickOutside));
</script>
