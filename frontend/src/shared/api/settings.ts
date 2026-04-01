import type { TechItem } from "@/shared/ui/TechnologiesList.vue";

import { apiFetch } from "./client";

export interface SettingsResponse {
  browser: { cdp_url: string };
  telegram: { bot_token: string; chat_id: string };
  hh: { frequency: number; min_score: number };
  ollama: {
    host: string;
    api_key: string;
    model: string;
    llm_instructions: string;
    technologies: TechItem[];
  };
  updated_at: string | null;
}

export interface SettingsUpdatePayload {
  browser?: { cdp_url?: string };
  telegram?: { bot_token?: string; chat_id?: string };
  hh?: { frequency?: number; min_score?: number };
  ollama?: {
    host?: string;
    api_key?: string;
    model?: string;
    llm_instructions?: string;
    technologies?: TechItem[];
  };
}

export const settingsApi = {
  get: () => apiFetch<SettingsResponse>("/api/v1/settings"),

  update: (data: SettingsUpdatePayload) =>
    apiFetch<SettingsResponse>("/api/v1/settings", { method: "PUT", body: JSON.stringify(data) }),
};
