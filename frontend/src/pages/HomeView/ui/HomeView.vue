<template>
  <div class="relative min-h-full">
    <AuroraBackground
      :color-stops="['#171d18', '#7cff67', '#666a36']"
      :amplitude="0.9"
      :blend="0.1"
      :speed="0.6"
      :intensity="0.5"
      class="w-full h-full"
      ref="auroraRef"
    />

    <div class="absolute px-10 bottom-30 w-full">
      <BlurText
        :text="greeting"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-4xl font-bold text-center"
      />

      <BlurText
        v-if="vacanciesCount > 0"
        :text="`Мы нашли ${vacanciesCount} ${pluralizeVacancies(vacanciesCount)} для Вас. Как прекрасно.`"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-xl opacity-50 mt-3 text-center"
      />

      <BlurText
        v-else-if="hasSearchResumes"
        text="Пока вакансий нет, но скоро они обязательно появятся"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-xl opacity-50 mt-3 text-center"
      />

      <BlurText
        v-else
        text="Давайте добавим Ваши резюме?"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-xl opacity-50 mt-3 text-center"
      />

      <RouterLink v-if="vacanciesCount > 0 || hasSearchResumes" to="/vacancies">
        <Button variant="glow" glow-custom-class="mt-8" class="duration-250">
          <ArrowRight class="size-5" />
          К вакансиям
        </Button>
      </RouterLink>

      <RouterLink v-else to="/resumes">
        <Button variant="glow" glow-custom-class="mt-8" class="duration-250">
          <ArrowRight class="size-5" />
          К резюме
        </Button>
      </RouterLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ArrowRight } from "@lucide/vue";
import { computed, onBeforeUnmount, onMounted, ref, useTemplateRef } from "vue";

import { resumesApi } from "@/shared/api/resumes";
import { vacanciesApi } from "@/shared/api/vacancies";
import AuroraBackground from "@/shared/ui/AuroraBackground.vue";
import BlurText from "@/shared/ui/BlurText.vue";
import Button from "@/shared/ui/Button.vue";
import { pluralizeVacancies } from "@/entities/resume";

const auroraRef = useTemplateRef<{ containerRef: HTMLDivElement }>("auroraRef");

onBeforeUnmount(() => {
  if (auroraRef.value?.containerRef) {
    auroraRef.value.containerRef.style.visibility = "hidden";
  }
});

function getGreeting(): string {
  const hour = new Date().getHours();

  if (hour >= 5 && hour < 12) return "Доброе утро!";
  if (hour >= 12 && hour < 18) return "Добрый день!";
  if (hour >= 18 && hour < 23) return "Добрый вечер!";

  return "Доброй ночи!";
}

const greeting = computed(() => getGreeting());

const vacanciesCount = ref(0);
const hasSearchResumes = ref(false);

onMounted(async () => {
  try {
    const [vacancies, resumes] = await Promise.all([vacanciesApi.list(), resumesApi.list()]);

    vacanciesCount.value = vacancies.length;
    hasSearchResumes.value = resumes.some((r) => r.used_in_vacancy_search);
  } catch {
    // счётчики остаются 0/false если бэкенд недоступен
  }
});
</script>
