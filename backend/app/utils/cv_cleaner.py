"""
Очистка и нормализация резюме, извлечённых из PDF через pymupdf4llm.

Из сырого markdown оставляет только:
- желаемую должность,
- суммарный опыт работы,
- раздел «Обо мне»,
- записи об опыте работы с перечнем задач.
"""

import re

MONTHS_RU = r"(?:Январь|Февраль|Март|Апрель|Май|Июнь|Июль|Август|Сентябрь|Октябрь|Ноябрь|Декабрь)"

SKIP_SECTION_NAMES = frozenset(
    {
        "желаемая должность и зарплата",
        "образование",
        "навыки",
        "дополнительная информация",
        "среднее специальное",
        "высшее образование",
        "бакалавриат",
        "магистратура",
        "достижения",
    }
)


class CvCleaner:
    def clean(self, text: str) -> str:
        """
        Принимает сырой markdown резюме, извлечённый из PDF, и возвращает
        очищенный markdown с минимально необходимой структурой:
        желаемая должность, суммарный опыт, раздел «Обо мне» и опыт работы.
        """
        lines = [line.rstrip() for line in text.split("\n") if not self._should_skip_line(line)]

        title = self._extract_job_title(lines)
        experience = self._extract_total_experience(lines)
        bio = self._extract_bio(lines)
        entries = self._extract_work_experience(lines)

        return self._format(title, experience, bio, entries)

    def _should_skip_line(self, line: str) -> bool:
        """
        Возвращает True для строк, которые нужно исключить из дальнейшей обработки:
        - вставки изображений (`**==> picture…`),
        - служебная строка «резюме обновлено»,
        - строки с диапазоном дат вида «Январь 2022 — Август 2023 1 год 8 месяцев».
        """
        s = line.strip()

        if re.match(r"^\*\*==> picture", s):
            return True

        if "резюме обновлено" in s.lower():
            return True

        if re.match(rf"^{MONTHS_RU}\s+\d{{4}}\s*[—–-]", s):
            return True

        return False

    def _extract_job_title(self, lines: list[str]) -> str:
        """
        Извлекает желаемую должность из секции «Желаемая должность и зарплата».

        Возвращает строку с названием должности или пустую строку, если не найдена.
        """
        in_section = False

        for line in lines:
            s = line.strip()

            if re.search(r"желаемая должность", s, re.IGNORECASE):
                in_section = True
                continue

            if not in_section:
                continue

            m = re.match(r"^## \*\*(.+?)\*\*\s*$", s)

            if m:
                return m.group(1).strip()

            m = re.match(r"^## (.+)$", s)

            if m:
                title = m.group(1).strip().strip("*").strip()

                if title.lower() not in SKIP_SECTION_NAMES:
                    return title

        return ""

    def _extract_total_experience(self, lines: list[str]) -> str:
        """
        Извлекает суммарный опыт работы из строки вида «Опыт работы — 5 лет 1 месяц».

        Возвращает только продолжительность или пустую строку, если не найдена.
        """
        for line in lines:
            m = re.search(r"Опыт работы\s*[—–-]\s*(.+)", line)

            if not m:
                continue

            raw = m.group(1).strip()
            m2 = re.match(
                r"(\d+\s+(?:лет|год|года)(?:\s+\d+\s+месяц(?:ев|а)?)?"
                r"|\d+\s+месяц(?:ев|а)?)",
                raw,
            )

            return m2.group(1).strip() if m2 else raw

        return ""

    def _extract_bio(self, lines: list[str]) -> str:
        """
        Извлекает текст из секции «Обо мне» внутри «Дополнительной информации».

        Возвращает объединённый текст или пустую строку, если секция не найдена.
        """
        in_section = False
        collecting = False
        parts: list[str] = []

        for line in lines:
            s = line.strip()

            if re.search(r"дополнительная информация", s, re.IGNORECASE):
                in_section = True
                continue

            if not in_section:
                continue

            if not collecting:
                m = re.search(r"Обо мне\s+(.+)", s)

                if m:
                    parts.append(m.group(1).strip())
                    collecting = True
            else:
                if s and not s.startswith("#") and not s.startswith(">"):
                    parts.append(s)

        return "\n\n".join(parts)

    def _parse_blockquote_company(self, line: str) -> tuple[str | None, str | None]:
        """
        Извлекает название компании и подсказку о должности из строки-цитаты (blockquote)
        с **жирным** именем компании.

        Возвращает кортеж (компания, должность), где должность может быть None,
        если она не указана в той же строке.
        """
        s = line.strip()

        if not s.startswith(">"):
            return None, None

        content = s[1:].strip()

        for m in re.finditer(r"\*\*([^*]+)\*\*", content):
            name = m.group(1).strip()

            if re.match(rf"^{MONTHS_RU}", name):
                continue

            after = content[m.end():].strip()
            after = re.sub(rf"^{MONTHS_RU}\s+\d{{4}}\s*", "", after).strip()
            after = re.sub(r"^\d+\s+(?:лет|год|года)(?:\s+\d+\s+месяц(?:ев|а)?)?\s*", "", after).strip()
            after = re.sub(r"^\d+\s+месяц(?:ев|а)?\s*", "", after).strip()

            position = after if after and not re.search(r"\d", after) else None

            return name, position

        return None, None

    def _parse_position_h2(self, line: str) -> str | None:
        """
        Извлекает должность из обычного (не жирного) заголовка второго уровня `## Должность`.

        Возвращает строку с должностью или None, если строка не является заголовком должности.
        """
        s = line.strip()
        m = re.match(r"^## (?!\*\*)(.+)$", s)

        if not m:
            return None

        pos = m.group(1).strip().rstrip(":")

        if pos.lower() in SKIP_SECTION_NAMES:
            return None

        return pos

    def _is_tech_section(self, line: str) -> bool:
        """Возвращает True, если строка является заголовком секции технологий."""
        s = line.lower().strip()
        return bool(re.match(r"^(?:#{1,3}\s+)?(?:стек|технологии)\b", s))

    def _extract_work_experience(self, lines: list[str]) -> list[dict]:
        """
        Извлекает все записи об опыте работы из секции между
        «Опыт работы» и «Образование».

        Возвращает список словарей с ключами ``company``, ``position``, ``bullets``.
        """
        exp_start = -1
        exp_end = len(lines)

        for i, line in enumerate(lines):
            if exp_start == -1 and re.search(r"Опыт работы\s*[—–-]", line):
                exp_start = i + 1
            elif exp_start != -1 and re.match(r"^##\s+Образование\s*$", line.strip(), re.IGNORECASE):
                exp_end = i
                break

        if exp_start == -1:
            return []

        entries: list[dict] = []
        company: str | None = None
        position: str | None = None
        bullets: list[str] = []
        in_tech = False

        def flush() -> None:
            if company and position and bullets:
                entries.append({"company": company, "position": position, "bullets": list(bullets)})

        for line in lines[exp_start:exp_end]:
            s = line.strip()

            if not s:
                continue

            if self._is_tech_section(s):
                in_tech = True
                continue

            m = re.match(r"^## \*\*(.+?)\*\*\s*$", s)

            if m:
                name = m.group(1).strip()

                if name.lower().rstrip(":") not in SKIP_SECTION_NAMES and name != company:
                    flush()
                    company, position, bullets, in_tech = name, None, [], False

                continue

            bq_company, bq_position = self._parse_blockquote_company(line)

            if bq_company:
                if bq_company != company:
                    flush()
                    company, position, bullets, in_tech = bq_company, None, [], False

                    if bq_position:
                        position = bq_position

                continue

            pos = self._parse_position_h2(line)

            if pos and company:
                if position and bullets:
                    flush()
                    bullets = []

                position = pos
                in_tech = False
                continue

            if company and position and not in_tech and s.startswith("- "):
                bullets.append(s)

        flush()

        return entries

    def _format(self, title: str, experience: str, bio: str, entries: list[dict]) -> str:
        """
        Собирает финальный markdown из извлечённых фрагментов:
        должность, опыт, опциональная биография и записи об опыте работы.
        """
        parts = [
            f"**Желаемая должность**: {title}.",
            f"**Опыт работы**: {experience}",
            "",
        ]

        if bio:
            parts += ["# Обо мне:", bio, ""]

        parts.append("# Опыт работы:")

        for i, entry in enumerate(entries, 1):
            parts.append(f"{i}. {entry['company']}")
            parts.append(f"Должность: {entry['position']}")
            parts.append("")
            parts.extend(entry["bullets"])
            parts.append("")

        return "\n".join(parts)
