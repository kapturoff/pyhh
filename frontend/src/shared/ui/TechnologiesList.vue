<template>
  <div class="border border-neutral-800 rounded-lg overflow-hidden">
    <div class="flex items-center gap-x-2 px-3 py-2 bg-neutral-900/50 border-b border-neutral-800">
      <span class="text-xs text-neutral-500 flex-1">Технология</span>
      <span class="text-xs text-neutral-500 w-16 text-center">Оценка</span>
      <span class="w-7" />
    </div>

    <div class="max-h-96 overflow-y-auto divide-y divide-neutral-800/60">
      <div
        v-for="(tech, idx) in technologies"
        :key="idx"
        class="flex items-center gap-x-2 px-3 py-1.5 group hover:bg-neutral-900/30 transition-colors"
      >
        <div class="relative flex-1 flex items-center group/name">
          <input
            :ref="(el) => (nameInputs[idx] = el as HTMLInputElement)"
            v-model="tech.name"
            type="text"
            placeholder="Технология"
            class="flex-1 bg-transparent text-sm text-neutral-200 placeholder:text-neutral-700 focus:outline-none pr-5 min-w-0"
            @focus="focusedIdx = idx"
            @blur="focusedIdx = null"
            @keydown.delete="tech.name === '' && removeTech(idx)"
            @keydown.backspace="tech.name === '' && removeTech(idx)"
          />
          <PencilIcon
            class="absolute right-0 size-3 text-neutral-500 transition-opacity pointer-events-none"
            :class="focusedIdx === idx ? 'opacity-0' : 'opacity-0 group-hover/name:opacity-100'"
          />
        </div>

        <div class="flex items-center gap-x-1 shrink-0">
          <input
            v-model.number="tech.score"
            type="number"
            min="0"
            max="10"
            placeholder="0"
            class="w-10 placeholder:opacity-25 bg-transparent text-sm text-center text-neutral-200 focus:outline-none border border-transparent hover:border-neutral-700 focus:border-neutral-600 transition-colors [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
            @keydown.enter.prevent="addTech"
          />
          <span class="text-xs text-neutral-700 shrink-0">/10</span>
        </div>

        <button
          type="button"
          class="w-7 flex justify-center opacity-0 group-focus-within:opacity-100 group-hover:opacity-100 text-neutral-600 hover:text-red-400 transition-all cursor-pointer"
          @click="removeTech(idx)"
        >
          <XIcon :size="14" />
        </button>
      </div>
    </div>

    <div class="px-3 py-2 border-t border-neutral-800">
      <button
        type="button"
        class="cursor-pointer flex items-center gap-x-1.5 text-xs text-emerald-500 hover:text-emerald-400 transition-colors"
        @click="addTech"
      >
        <PlusIcon :size="13" />
        Добавить технологию
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref } from "vue";
import { PencilIcon, PlusIcon, XIcon } from "@lucide/vue";

export interface TechItem {
  name: string;
  score: number | null;
}

const technologies = defineModel<TechItem[]>({ required: true });

const nameInputs: (HTMLInputElement | null)[] = [];
const focusedIdx = ref<number | null>(null);

function removeTech(idx: number) {
  technologies.value = technologies.value.filter((_, i) => i !== idx);
}

async function addTech() {
  technologies.value = [...technologies.value, { name: "", score: null }];

  await nextTick();

  nameInputs[technologies.value.length - 1]?.focus();
}
</script>
