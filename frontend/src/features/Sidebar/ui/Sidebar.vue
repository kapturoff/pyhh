<template>
  <!-- class="bg-linear-to-t from-neutral-950/10 to-neutral-900 shrink-0 w-64 h-full px-1 flex flex-col py-6 shadow-xl z-10 border-r border-neutral-900" -->
  <aside
  class="bg-neutral-900 shrink-0 w-64 h-full px-1 flex flex-col py-6 shadow-xl z-10 border-r border-neutral-900"
  >
    <router-link to="/" class="flex items-center justify-center mt-6 mb-6 group/logo">
      <span
        class="group-hover/logo:filter-[drop-shadow(0_0_10px_#fff)] filter-[drop-shadow(0_0_10px_#f0f0f0D0)] transition-[filter] text-3xl font-light bg-linear-to-r from-neutral-200 to-neutral-400 bg-clip-text text-transparent"
      >
        py
      </span>

      <GradientText
        :colors="['#27ff64', '#34d399', '#10b981']"
        :animation-speed="3"
        :yoyo="false"
        class-name="!font-black !mx-0 text-4xl !ml-0.5 !rounded-none group-hover/logo:filter-[drop-shadow(0_0_10px_#27ff64A0)] filter-[drop-shadow(0_0_10px_#27ff6480)] transition-[filter] duration-1000! ease-in-out"
      >
        HH
      </GradientText>
    </router-link>

    <nav class="flex-1 mt-6">
      <ul class="space-y-0">
        <li v-for="(item, idx) in navItems" :key="idx">
          <RouterLink
            :to="item.href"
            class="flex font-medium items-center py-1.5 px-5 rounded-md transition hover:bg-neutral-950/40"
            :class="{
              'text-emerald-400': isActive(item),
              'text-neutral-500 hover:text-neutral-200': !isActive(item),
            }"
          >
            <component :is="item.icon" :size="16" />
            <span class="ml-2.5">{{ item.label }}</span>
          </RouterLink>
        </li>
      </ul>
    </nav>
  </aside>
</template>

<script setup lang="ts">
import { BriefcaseIcon, FileIcon, HomeIcon, SettingsIcon, type LucideIcon } from "@lucide/vue";
import { ref } from "vue";
import { RouterLink, useRoute } from "vue-router";

import GradientText from "@/shared/ui/GradientText.vue";

interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

const navItems = ref<NavItem[]>([
  { label: "Главная страница", href: "/", icon: HomeIcon },
  { label: "Вакансии", href: "/vacancies", icon: BriefcaseIcon },
  { label: "Резюме", href: "/resumes", icon: FileIcon },
  { label: "Настройки", href: "/settings", icon: SettingsIcon },
]);

const route = useRoute();

function isActive(item: NavItem) {
  return route.path === item.href || route.path.startsWith(item.href + "/");
}
</script>
