import type { Vacancy } from "@/entities/vacancy";

import { apiFetch } from "./client";

interface VacancyListParams {
  resume_id?: string;
  has_notified?: boolean;
  show_archived?: boolean;
}

export const vacanciesApi = {
  list: (params?: VacancyListParams) => {
    const qs = new URLSearchParams();

    if (params?.resume_id) qs.set("resume_id", params.resume_id);
    if (params?.has_notified !== undefined) qs.set("has_notified", String(params.has_notified));
    if (params?.show_archived) qs.set("show_archived", "true");

    const query = qs.size > 0 ? `?${qs}` : "";

    return apiFetch<Vacancy[]>(`/api/v1/vacancies${query}`);
  },

  get: (id: string) => apiFetch<Vacancy>(`/api/v1/vacancies/${id}`),

  patch: (id: string, payload: Partial<Vacancy>) =>
    apiFetch<Vacancy>(`/api/v1/vacancies/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  sync: () => apiFetch<{ success: boolean }>("/api/v1/vacancies/sync", { method: "POST" }),
};
