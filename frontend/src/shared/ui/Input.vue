<template>
  <input
    v-bind="$attrs"
    :value="modelValue"
    :name="name"
    :class="[
      'w-full bg-neutral-900 border rounded-lg px-3 py-2',
      'text-neutral-50 placeholder:text-neutral-600 text-sm',
      'focus:outline-none focus:ring-1 transition-colors',
      hasError
        ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20'
        : 'border-neutral-800 focus:border-emerald-700/60 focus:ring-emerald-700/20',
    ]"
    @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
  />
</template>

<script setup lang="ts">
defineOptions({ inheritAttrs: false });

interface InputProps {
  modelValue?: string | number;
  hasError?: boolean;
  name?: string;
}

withDefaults(defineProps<InputProps>(), {
  hasError: false,
});

const emit = defineEmits<{
  "update:modelValue": [value: string];
}>();
</script>
