<template>
  <div
    class="bg-[#080808] text-neutral-50 min-h-screen w-full flex justify-center items-center overflow-hidden"
  >
    <div
      class="w-[calc(100%-6rem)] h-200 bg-old-neutral-900 rounded-xl border border-neutral-900 flex overflow-hidden shadow-xl"
    >
      <Sidebar />

      <div class="max-w-full flex-1 h-full bg-neutral-950">
        <router-view v-slot="{ Component }">
          <transition name="blur">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Sidebar } from "@/features/Sidebar";
</script>

<style>
/* Transition styles for the entering and leaving elements */
.blur-enter-active,
.blur-leave-active {
  transition:
    opacity 0.5s ease,
    filter 0.5s ease; /* Transition both opacity and filter */
}

.blur-enter-from,
.blur-leave-to {
  opacity: 0;
  filter: blur(1rem); /* The starting and ending blur effect */
}

.blur-enter-to,
.blur-leave-from {
  opacity: 1;
  filter: blur(0); /* The final state (no blur) */
}
</style>
