<template>
  <GlowingBorder
    v-if="props.variant === 'glow'"
    as="button"
    color="#047857"
    :speed="'4s'"
    :thickness="1"
    custom-class="rounded-xl [&>div:last-child]:rounded-xl"
    :class="props.glowCustomClass"
  >
    <button :class="sharedClassName" v-bind="$attrs">
      <slot />
    </button>
  </GlowingBorder>

  <button v-else :class="sharedClassName" v-bind="$attrs">
    <slot />
  </button>
</template>

<script setup lang="ts">
import type { ButtonHTMLAttributes } from "vue";
import { computed } from "vue";
import GlowingBorder from "./GlowingBorder.vue";

interface ButtonProps extends /* @vue-ignore */ ButtonHTMLAttributes {
  variant?: "default" | "glow" | "delete";
  glowCustomClass?: string;
  class?: string;
}

const defaultClassName =
  "text-neutral-100 bg-neutral-500/10 px-5 py-1.5 rounded-xl hover:bg-neutral-500/20 transition-colors cursor-pointer flex items-center gap-x-2";

const variantClassName: Record<string, string> = {
  default: defaultClassName,
  glow: defaultClassName,
  delete: `${defaultClassName} hover:text-red-400`,
};

const sharedClassName = computed(() => {
  return [variantClassName[props.variant ?? "default"], props.class];
});

const props = defineProps<ButtonProps>();
</script>
