export interface Vacancy {
  vacancy_id: string;
  title: string;
  score?: number;
  base_info: string;
  content: string;
  has_notified: boolean;
  is_archived: boolean;
  related_resume?: string;
  matched_phrases_count?: number;
  correlation_score?: number;
  keywords_to_add?: string[];
  experience_examples_to_add?: string[];
  pros?: string[];
  cons?: string[];
}

export function pluralizeMatches(n: number): string {
  const abs = Math.abs(n) % 100;
  const mod10 = abs % 10;

  if (abs >= 11 && abs <= 19) {
    return "совпадений";
  }

  if (mod10 === 1) {
    return "совпадение";
  }

  if (mod10 >= 2 && mod10 <= 4) {
    return "совпадения";
  }

  return "совпадений";
}
