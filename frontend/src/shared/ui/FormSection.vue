<template>
  <section class="flex flex-col gap-y-5">
    <div class="border-b border-neutral-800 pb-3">
      <h2 class="text-base font-semibold text-neutral-100">{{ title }}</h2>

      <p v-if="description" class="text-sm text-neutral-500 mt-1 leading-relaxed">
        {{ description }}
      </p>
    </div>

    <slot />
  </section>
</template>

<script setup lang="ts">
interface FormSectionProps {
  title: string;
  description?: string;
}

defineProps<FormSectionProps>();
</script>
