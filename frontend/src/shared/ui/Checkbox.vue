<template>
  <label
    class="flex items-center gap-x-2 group"
    :class="disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'"
  >
    <input
      type="checkbox"
      :checked="modelValue"
      :disabled="disabled"
      class="sr-only"
      @change="emit('update:modelValue', ($event.target as HTMLInputElement).checked)"
    />

    <div
      class="size-4 shrink-0 rounded border transition-colors flex items-center justify-center"
      :class="
        modelValue ? 'bg-emerald-700 border-emerald-600' : 'bg-neutral-900 border-neutral-700'
      "
    >
      <svg v-if="modelValue" viewBox="0 0 10 8" fill="none" class="size-2.5">
        <path
          d="M1 4L3.5 6.5L9 1"
          stroke="white"
          stroke-width="1.5"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </div>

    <span
      class="text-sm text-neutral-300"
      :class="!disabled ? 'group-hover:text-neutral-100 transition-colors' : ''"
    >
      <slot />
    </span>
  </label>
</template>

<script setup lang="ts">
interface CheckboxProps {
  modelValue?: boolean;
  disabled?: boolean;
}

withDefaults(defineProps<CheckboxProps>(), {
  modelValue: false,
  disabled: false,
});

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
}>();
</script>
