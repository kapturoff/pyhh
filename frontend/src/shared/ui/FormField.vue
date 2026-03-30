<template>
  <div class="flex flex-col gap-y-1.5">
    <label v-if="label" class="text-sm font-medium text-neutral-300">
      {{ label }}
    </label>

    <slot />

    <p v-if="description" class="text-xs text-neutral-500 leading-relaxed">
      {{ description }}
    </p>

    <p v-if="error" class="text-xs text-red-400">
      {{ error }}
    </p>
  </div>
</template>

<script setup lang="ts">
interface FormFieldProps {
  label?: string;
  description?: string;
  error?: string;
}

defineProps<FormFieldProps>();
</script>
