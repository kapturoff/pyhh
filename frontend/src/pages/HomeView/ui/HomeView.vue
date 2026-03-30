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
        text="Привет!"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-4xl font-bold text-center"
      />

      <BlurText
        :text="`Мы нашли ${vacanciesCount} вакансий для вас`"
        animate-by="words"
        direction="top"
        :delay="200"
        class="text-xl opacity-50 mt-3 text-center"
      />

      <RouterLink to="/vacancies">
        <Button variant="glow" glow-custom-class="mt-8" class="duration-250">
          <ArrowRight class="size-5" />
          Посмотреть вакансии
        </Button>
      </RouterLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ArrowRight } from "@lucide/vue";
import { onBeforeUnmount, onMounted, ref, useTemplateRef } from "vue";

import { vacanciesApi } from "@/shared/api/vacancies";
import AuroraBackground from "@/shared/ui/AuroraBackground.vue";
import BlurText from "@/shared/ui/BlurText.vue";
import Button from "@/shared/ui/Button.vue";

const auroraRef = useTemplateRef<{ containerRef: HTMLDivElement }>("auroraRef");

onBeforeUnmount(() => {
  if (auroraRef.value?.containerRef) {
    auroraRef.value.containerRef.style.visibility = "hidden";
  }
});

const vacanciesCount = ref(0);

onMounted(async () => {
  try {
    const vacancies = await vacanciesApi.list();

    vacanciesCount.value = vacancies.length;
  } catch {
    // счётчик остаётся 0 если бэкенд недоступен
  }
});
</script>
