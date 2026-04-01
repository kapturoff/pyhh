<template>
  <aside
    class="bg-neutral-950 shrink-0 w-64 h-full px-1 flex flex-col py-6 shadow-xl border-r border-neutral-900"
  >
    <router-link to="/" class="flex items-center justify-center mb-6">
      <span class="text-3xl font-light text-neutral-200">py</span>

      <GradientText
        :colors="['#27ff64', '#34d399', '#10b981']"
        :animation-speed="3"
        :yoyo="false"
        class-name="!font-black !mx-0 text-4xl !ml-0.5 !rounded-none"
      >
        HH
      </GradientText>
    </router-link>

    <nav class="flex-1">
      <ul class="space-y-0">
        <li v-for="(item, idx) in navItems" :key="idx">
          <RouterLink
            :to="item.href"
            class="flex items-center py-2 px-4 rounded-md transition hover:bg-neutral-900/50"
            :class="{
              'text-emerald-400': isActive(item),
              'text-neutral-500 hover:text-neutral-200': !isActive(item),
            }"
          >
            <component :is="item.icon" :size="16" />
            <span class="ml-2">{{ item.label }}</span>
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
  { label: "Резюме", href: "/resumes", icon: FileIcon },
  { label: "Вакансии", href: "/vacancies", icon: BriefcaseIcon },
  { label: "Настройки", href: "/settings", icon: SettingsIcon },
]);

const route = useRoute();

function isActive(item: NavItem) {
  return route.path === item.href || route.path.startsWith(item.href + "/");
}
</script>
