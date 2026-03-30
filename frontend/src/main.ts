import "./assets/css/main.css";

import { createApp } from "vue";
import { createMemoryHistory, createRouter, type RouteRecordRaw } from "vue-router";

import { HomeView } from "@/pages/HomeView";
import { ResumesView } from "@/pages/ResumesView";
import { SettingsView } from "@/pages/SettingsView";
import { VacanciesView } from "@/pages/VacanciesView";

import App from "@/App.vue";

const routes: readonly RouteRecordRaw[] = [
  { path: "/", component: HomeView },
  { path: "/settings", component: SettingsView },
  { path: "/resumes/:resume_id?", component: ResumesView },
  { path: "/vacancies/:vacancy_id?", component: VacanciesView },
];

export const router = createRouter({
  history: createMemoryHistory(),
  routes,
});

const app = createApp(App);

app.use(router);

app.mount("#app");
