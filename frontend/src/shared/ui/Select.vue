<template>
  <div class="relative">
    <select
      :value="modelValue"
      :class="[
        'w-full bg-neutral-900 border rounded-lg px-3 py-1.5 pr-8',
        'text-neutral-400 hover:text-neutral-50 transition-colors text-sm appearance-none cursor-pointer',
        'focus:outline-none focus:ring-1 transition-colors',
        hasError
          ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20'
          : 'border-neutral-800 focus:border-emerald-700/60 focus:ring-emerald-700/20',
      ]"
      @change="emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
    >
      <slot />
    </select>

    <ChevronDownIcon
      class="absolute right-2.5 top-1/2 -translate-y-1/2 size-3.5 text-neutral-500 pointer-events-none"
    />
  </div>
</template>

<script setup lang="ts">
import { ChevronDownIcon } from "@lucide/vue";

interface SelectProps {
  modelValue?: string;
  hasError?: boolean;
}

withDefaults(defineProps<SelectProps>(), {
  hasError: false,
});

const emit = defineEmits<{
  "update:modelValue": [value: string];
}>();
</script>
