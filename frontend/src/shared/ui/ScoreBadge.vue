<template>
  <div
    class="rounded-xl flex items-center justify-center shrink-0 font-bold border"
    :class="[sizeClass, colorClass]"
  >
    <span v-if="score != null" class="text-sm leading-none tabular-nums">{{ score }}</span>
    <span v-else class="text-base leading-none text-neutral-600">—</span>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";

import { useSettings } from "@/shared/composables/useSettings";

interface ScoreBadgeProps {
  score?: number;
  size?: "sm" | "md";
}

const props = withDefaults(defineProps<ScoreBadgeProps>(), {
  size: "md",
});

const { minScore } = useSettings();

const sizeClass = computed(() => (props.size === "sm" ? "size-9" : "size-11"));

const colorClass = computed(() => {
  if (props.score == null) {
    return "bg-neutral-800/60 border-neutral-700/40";
  }

  if (minScore.value == null) {
    return "bg-neutral-800/60 text-neutral-300 border-neutral-700/40";
  }

  const min = minScore.value;
  const mid = min + (100 - min) / 2;

  if (props.score < min) {
    return "bg-red-900/30 text-red-400 border-red-800/40";
  }

  if (props.score < mid) {
    return "bg-amber-900/30 text-amber-400 border-amber-700/40";
  }

  return "bg-emerald-900/40 text-emerald-400 border-emerald-800/40";
});
</script>
