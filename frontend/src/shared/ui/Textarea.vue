<template>
  <textarea
    v-bind="$attrs"
    :value="modelValue"
    :class="[
      'w-full bg-neutral-900 border rounded-lg px-3 py-2',
      'text-neutral-50 placeholder:text-neutral-600 text-sm leading-relaxed',
      'focus:outline-none focus:ring-1 transition-colors resize-none',
      hasError
        ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20'
        : 'border-neutral-800 focus:border-emerald-700/60 focus:ring-emerald-700/20',
    ]"
    @input="emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
  />
</template>

<script setup lang="ts">
defineOptions({ inheritAttrs: false });

interface TextareaProps {
  modelValue?: string;
  hasError?: boolean;
}

withDefaults(defineProps<TextareaProps>(), {
  hasError: false,
});

const emit = defineEmits<{
  "update:modelValue": [value: string];
}>();
</script>
