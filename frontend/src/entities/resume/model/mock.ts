import type { Resume } from "./types";

export const mockResumes: Resume[] = [
  {
    resume_id: "r-001",
    name: "Frontend Developer (Senior)",
    content: `Более 7 лет коммерческой разработки на React, TypeScript и Node.js. Участвовал в создании высоконагруженных SaaS-платформ с аудиторией свыше 500 000 пользователей.

Глубокий опыт с GraphQL, REST API, WebSockets и оптимизацией производительности приложений. Успешно руководил командой из 5 разработчиков, выстраивал процессы code review и CI/CD на основе GitHub Actions и Docker.

Стек: React, Next.js, TypeScript, TailwindCSS, Node.js, PostgreSQL, Redis, Docker, GraphQL.

Умею работать в условиях сжатых сроков и неопределённости, быстро адаптируюсь к новым технологиям. Владею английским на уровне B2+. Открыт к позициям в продуктовых компаниях и стартапах.`,
    settings: {
      experience: "Более 6 лет",
      work_type: ["Удалённо", "Гибрид"],
    },
    is_imported: true,
    used_in_vacancy_search: true,
    matched_vacancies_count: 42,
  },
  {
    resume_id: "r-002",
    name: "Full-Stack Developer",
    content: `Разработчик с 4-летним опытом в создании веб-приложений на Vue.js и FastAPI. Специализируюсь на построении внутренних инструментов и автоматизации бизнес-процессов.

Имею опыт с PostgreSQL, Redis, Docker Compose и базовыми принципами DevOps. Создавал REST API для мобильных и веб-клиентов, работал с системами очередей (RabbitMQ, Celery).

Стек: Vue 3, Nuxt.js, TypeScript, Python, FastAPI, PostgreSQL, Docker, Redis.

Готов к изучению новых стеков и технологий. Предпочитаю гибкую занятость и стартап-среду.`,
    settings: {
      experience: "От 3 до 6 лет",
      work_type: ["Удалённо", "Частичная занятость"],
    },
    is_imported: false,
    used_in_vacancy_search: false,
    matched_vacancies_count: 7,
  },
  {
    resume_id: "r-003",
    name: "React / Next.js Developer",
    content: `Специализируюсь на разработке современных пользовательских интерфейсов с использованием React, Next.js, TailwindCSS и TypeScript.

Имею 2 года опыта в продуктовых компаниях, где участвовал в релизах новых фич от проектирования до деплоя. Умею работать с дизайн-системами, адаптивной вёрсткой и анимациями (Framer Motion, GSAP).

Стремлюсь к написанию чистого, поддерживаемого кода с хорошим тестовым покрытием (Jest, React Testing Library).`,
    settings: {
      experience: "От 1 до 3 лет",
      work_type: ["Удалённо"],
    },
    is_imported: false,
    used_in_vacancy_search: false,
    matched_vacancies_count: 21,
  },
  {
    resume_id: "r-004",
    name: "AI/ML Frontend Engineer",
    content: `Разрабатываю интерфейсы для AI-продуктов: чат-боты, дашборды, интеграции с OpenAI и Ollama. Умею работать с потоковыми ответами LLM, реализовывать Markdown-рендеринг и сложные формы для конфигурации моделей.

Опыт работы с Vue 3 (Composition API), Pinia, WebSockets и REST. В свободное время занимаюсь fine-tuning небольших моделей и созданием AI-агентов на Python.

Стек: Vue 3, TypeScript, Python, FastAPI, OpenAI API, LangChain, Docker.

Открыт к проектам на стыке AI и продуктового фронтенда.`,
    settings: {
      experience: "От 1 до 3 лет",
      work_type: ["Удалённо", "Гибрид"],
    },
    is_imported: false,
    used_in_vacancy_search: false,
  },
];
