# Источники материалов

Ниже — откуда взяты задания, PDF-комплекты и стек. Тренажёр использует
**авторские вариации** по мотивам этих материалов; сами PDF организаторов в
репозиторий не включены.

## Муниципальный этап ВсОШ 2025/26 — профиль «Информационная безопасность»

Комплекты (теория — проектный тур Red/Blue Team; практика — CTF: crypto, misc,
web, reverse, forensics, szi):

| Классы | Ссылка |
|---|---|
| 7–8 | https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2025-2026/7-8-klass/ |
| 9 | https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2025-2026/9-klass/ |
| 9–11 (решения теории) | https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2025-2026/9-11-klass/ |
| 10–11 | https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2025-2026/10-11-klass/ |

Прямые PDF (лежат в `pro-schools.ru/olimpiady/pdf/2025-26/mun/secr/`):

- `tasks-secr-7-8-teor-mun-msk-25-26.pdf`
- `tasks-secr-7-8-prak-mun-msk-25-26.pdf`
- `krit-secr-7-8-teor-mun-msk-25-26.pdf`
- `tasks-secr-9-11-teor-mun-msk-25-26.pdf`
- `krit-secr-9-11-teor-mun-msk-25-26.pdf`
- `tasks-secr-9-prak-mun-msk-25-26.pdf`
- `tasks-secr-10-11-prak-mun-msk-25-26.pdf`

Дубликат на onlyege.ru:

- https://onlyege.ru/informacionnaya-bezopasnost-municipalnyj-etap-2025-2026-7-11-klassy-teoriya-i-praktika/

## Сириус — муниципальный этап 2025

- https://siriusolymp.ru/2025/municipal/inf_security
  (требования, баллы, текстовые и видеоразборы 7–8 / 9–10 / 11 классов)

## Муниципальный этап 2024/25 — 10–11 классы

- https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2024-2025/10-11-klass/
- Использованные PDF: `tasks-tech-10-11-teor-secr-mun-msk-24-25.pdf`,
  `ans-tech-10-11-teor-secr-mun-msk-24-25.pdf`

## Локальный архив (вне репозитория)

В рабочей копии PDF лежат в `olymp_archive_11/<год>/`. Они не коммитятся и не
распространяются репозиторием — это материалы организаторов, доступные по
ссылкам выше.

## Технологический стек

- Flask — https://flask.palletsprojects.com/ (образ `python:3.12-slim`)
- nginx — https://nginx.org/ (образ `nginx:alpine`)
- Ubuntu 24.04 — базовый образ для SSH-стендов
- Google Fonts: Inter, JetBrains Mono, Manrope — https://fonts.google.com/
- MathJax 3 (CDN jsDelivr) — https://www.mathjax.org/

## Замечание

Права на олимпиадные задания принадлежат их организаторам. Здесь они
используются в учебных целях как основа для авторских вариаций. Если вы
правообладатель и хотите убрать упоминание/материал — откройте issue.
