export interface ResumeSettings {
  experience: string;
  work_type: string[];
}

export interface Resume {
  resume_id: string;
  settings: ResumeSettings;
  name: string;
  content: string;
  is_imported: boolean;
  used_in_vacancy_search: boolean;
  matched_vacancies_count?: number;
}
