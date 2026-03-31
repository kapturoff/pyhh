<template>
  <div class="relative">
    <input
      v-bind="$attrs"
      :value="modelValue"
      :name="name"
      :type="visible ? 'text' : 'password'"
      :class="[
        'w-full bg-neutral-900 border rounded-lg px-3 py-2 pr-9',
        'text-neutral-50 placeholder:text-neutral-600 text-sm',
        'focus:outline-none focus:ring-1 transition-colors',
        'border-neutral-800 focus:border-emerald-700/60 focus:ring-emerald-700/20',
      ]"
      @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />

    <button
      type="button"
      tabindex="-1"
      class="absolute right-2.5 top-1/2 -translate-y-1/2 text-neutral-500 hover:text-neutral-300 transition-colors cursor-pointer"
      @click="visible = !visible"
    >
      <EyeOffIcon v-if="visible" :size="15" />
      <EyeIcon v-else :size="15" />
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { EyeIcon, EyeOffIcon } from "@lucide/vue";

defineOptions({ inheritAttrs: false });

interface PasswordInputProps {
  modelValue?: string;
  name?: string;
}

defineProps<PasswordInputProps>();

const emit = defineEmits<{
  "update:modelValue": [value: string];
}>();

const visible = ref(false);
</script>
