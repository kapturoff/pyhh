<template>
  <aside class="bg-neutral-950 shrink-0 w-64 h-full px-1 flex flex-col py-6 shadow-xl border-r border-neutral-900">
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
import { ref } from "vue";
import { RouterLink, useRoute } from "vue-router";

import { BriefcaseIcon, FileIcon, HomeIcon, SettingsIcon, type LucideIcon } from "@lucide/vue";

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
