import type { Resume, ResumeSettings } from "@/entities/resume";

import { apiFetch } from "./client";

interface ResumeCreatePayload {
  name: string;
  content: string;
  is_imported: boolean;
  used_in_vacancy_search: boolean;
  settings: ResumeSettings;
}

interface ResumeUpdatePayload {
  name?: string;
  content?: string;
  is_imported?: boolean;
  used_in_vacancy_search?: boolean;
  settings?: ResumeSettings;
}

export const resumesApi = {
  list: () => apiFetch<Resume[]>("/api/v1/resumes"),

  get: (id: string) => apiFetch<Resume>(`/api/v1/resumes/${id}`),

  create: (data: ResumeCreatePayload) =>
    apiFetch<Resume>("/api/v1/resumes", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  update: (id: string, data: ResumeUpdatePayload) =>
    apiFetch<Resume>(`/api/v1/resumes/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  delete: (id: string) => apiFetch<void>(`/api/v1/resumes/${id}`, { method: "DELETE" }),

  startImport: () =>
    apiFetch<{ status: "started" | "already_running" }>("/api/v1/resumes/import", {
      method: "POST",
    }),

  getImportStatus: () =>
    apiFetch<{ status: "idle" | "running" | "error"; error: string | null }>(
      "/api/v1/resumes/import/status",
    ),
};
