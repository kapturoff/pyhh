<template>
  <span
    class="shrink-0 text-xs px-2 py-0.5 rounded-full border"
    :class="variantClass"
  >
    <slot />
  </span>
</template>

<script setup lang="ts">
import { computed } from "vue";

type TagVariant = "emerald" | "neutral" | "amber" | "red";

const props = withDefaults(defineProps<{ variant?: TagVariant }>(), {
  variant: "emerald",
});

const variantClass = computed(
  () =>
    ({
      emerald: "bg-emerald-900/30 text-emerald-400 border-emerald-800/40",
      neutral: "bg-neutral-800/60 text-neutral-400 border-neutral-700/40",
      amber: "bg-amber-900/30 text-amber-400 border-amber-700/40",
      red: "bg-red-900/30 text-red-400 border-red-800/40",
    })[props.variant],
);
</script>
