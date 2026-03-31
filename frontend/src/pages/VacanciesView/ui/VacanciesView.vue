<template>
  <div class="max-w-full h-full flex flex-col overflow-hidden relative">
    <div
      class="shrink-0 flex items-center justify-between px-8 py-4 border-b border-neutral-800 bg-neutral-950/90 backdrop-blur-sm sticky top-0 z-10"
    >
      <h1 class="text-lg font-semibold text-neutral-100">Вакансии</h1>

      <div class="flex items-center gap-x-2">
        <button
          class="text-neutral-500 hover:text-neutral-200 transition-colors cursor-pointer p-1.5 rounded-lg hover:bg-neutral-800/60"
          title="Обновить список"
          @click="loadData"
        >
          <RefreshCwIcon :size="16" :class="{ 'animate-spin': isLoading }" />
        </button>

        <FiltersPopup
          v-model:resume-filter="resumeFilter"
          v-model:sort-by="sortBy"
          v-model:only-with-score="onlyWithScore"
          v-model:only-with-matches="onlyWithMatches"
          v-model:only-with-resume="onlyWithResume"
          v-model:show-archived="showArchived"
          :resumes="resumes"
        />
      </div>
    </div>

    <div class="flex-1 overflow-y-auto px-8 py-6 pb-20">
      <div v-if="isLoading" class="flex items-center justify-center h-full">
        <Loader2Icon :size="28" class="animate-spin text-neutral-600" />
      </div>

      <div v-else-if="filteredVacancies.length > 0" class="flex flex-col gap-y-2.5">
        <VacancyCard
          v-for="vacancy in filteredVacancies"
          :key="vacancy.vacancy_id"
          :vacancy="vacancy"
          :related-resume="vacancy.related_resume ? resumeMap[vacancy.related_resume] : null"
          @click="openVacancy(vacancy)"
          @view-resume="onViewResume"
          @archive="onArchive"
        />
      </div>

      <div v-else class="flex flex-col items-center justify-center h-full gap-y-3 text-neutral-600">
        <BriefcaseIcon :size="40" />
        <p class="text-sm">
          {{ resumeFilter ? "Нет вакансий для выбранного резюме" : "Вакансии не найдены" }}
        </p>
      </div>
    </div>

    <div
      class="absolute inset-x-0 bottom-0 h-20 bg-linear-to-t from-neutral-950 to-transparent pointer-events-none"
    />
  </div>

  <VacancyModal
    v-if="selectedVacancy"
    v-model="showModal"
    :vacancy="selectedVacancy"
    :related-resume="
      selectedVacancy.related_resume ? resumeMap[selectedVacancy.related_resume] : null
    "
    @view-resume="onViewResume"
  />
</template>

<script setup lang="ts">
import { BriefcaseIcon, Loader2Icon, RefreshCwIcon } from "@lucide/vue";
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import type { Resume } from "@/entities/resume";
import type { Vacancy } from "@/entities/vacancy";
import { VacancyCard } from "@/entities/vacancy";
import { resumesApi } from "@/shared/api/resumes";
import { vacanciesApi } from "@/shared/api/vacancies";
import FiltersPopup from "@/shared/ui/FiltersPopup.vue";

import VacancyModal from "./VacancyModal.vue";

const route = useRoute();
const router = useRouter();

const vacancies = ref<Vacancy[]>([]);
const resumes = ref<Resume[]>([]);
const isLoading = ref(false);

const resumeMap = computed(() => Object.fromEntries(resumes.value.map((r) => [r.resume_id, r])));

const resumeFilter = ref("");
const sortBy = ref<"score" | "matches">("score");
const onlyWithScore = ref(false);
const onlyWithMatches = ref(false);
const onlyWithResume = ref(false);
const showArchived = ref(false);

const filteredVacancies = computed(() => {
  let list = showArchived.value
    ? vacancies.value
    : vacancies.value.filter((v) => !v.is_archived);

  if (resumeFilter.value) {
    list = list.filter((v) => v.related_resume === resumeFilter.value);
  }

  if (onlyWithScore.value) {
    list = list.filter((v) => v.score != null);
  }

  if (onlyWithMatches.value) {
    list = list.filter((v) => v.matched_phrases_count != null);
  }

  if (onlyWithResume.value) {
    list = list.filter((v) => v.related_resume != null);
  }

  return [...list].sort((a, b) => {
    if (sortBy.value === "matches") {
      return (b.matched_phrases_count ?? 0) - (a.matched_phrases_count ?? 0);
    }

    return (b.score ?? 0) - (a.score ?? 0);
  });
});

const showModal = ref(false);
const selectedVacancy = ref<Vacancy | null>(null);

function tryOpenByRouteParam(id: unknown) {
  if (!id) {
    return;
  }

  const found = vacancies.value.find((v) => v.vacancy_id === id);

  if (found) {
    selectedVacancy.value = found;
    showModal.value = true;
  } else {
    router.replace("/vacancies");
  }
}

async function loadData() {
  isLoading.value = true;

  try {
    [vacancies.value, resumes.value] = await Promise.all([
      vacanciesApi.list({ show_archived: true }),
      resumesApi.list(),
    ]);
  } catch (err) {
    console.error("Failed to load vacancies:", err);
  } finally {
    isLoading.value = false;
  }
}

async function onArchive(vacancyId: string) {
  const vacancy = vacancies.value.find((v) => v.vacancy_id === vacancyId);

  if (!vacancy) {
    return;
  }

  const newArchived = !vacancy.is_archived;

  vacancy.is_archived = newArchived;

  try {
    await vacanciesApi.patch(vacancyId, { is_archived: newArchived });
  } catch (err) {
    console.error("Failed to archive vacancy:", err);
    vacancy.is_archived = !newArchived;
  }
}

onMounted(async () => {
  await loadData();
  tryOpenByRouteParam(route.params.vacancy_id);
});

watch(
  () => route.params.vacancy_id,
  (id) => tryOpenByRouteParam(id),
);

watch(showModal, (open) => {
  if (!open) {
    router.push("/vacancies");
  }
});

function openVacancy(vacancy: Vacancy) {
  selectedVacancy.value = vacancy;
  router.push(`/vacancies/${vacancy.vacancy_id}`);
}

function onViewResume(resumeId: string) {
  showModal.value = false;
  router.push(`/resumes/${resumeId}`);
}
</script>
