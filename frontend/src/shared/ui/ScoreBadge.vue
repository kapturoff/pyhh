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

interface ScoreBadgeProps {
  score?: number;
  size?: "sm" | "md";
}

const props = withDefaults(defineProps<ScoreBadgeProps>(), {
  size: "md",
});

const sizeClass = computed(() => (props.size === "sm" ? "size-9" : "size-11"));

const colorClass = computed(() => {
  if (props.score == null) {
    return "bg-neutral-800/60 border-neutral-700/40";
  }

  if (props.score >= 70) {
    return "bg-emerald-900/40 text-emerald-400 border-emerald-800/40";
  }

  if (props.score >= 40) {
    return "bg-amber-900/30 text-amber-400 border-amber-700/40";
  }

  return "bg-red-900/30 text-red-400 border-red-800/40";
});
</script>
