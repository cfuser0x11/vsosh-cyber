# vsosh-cyber — тренажёр ВсОШ «Информационная безопасность»

![CI](https://github.com/cfuser0x11/vsosh-cyber/actions/workflows/ci.yml/badge.svg)

Веб-тренажёр для подготовки к олимпиаде «Информатика. Профиль "Информационная
безопасность"» (муниципальный этап ВсОШ, Сириус). Внутри — теоретические тесты,
раздел обучения с разбором каждой темы и практические CTF-стенды (HTTP и SSH).

Всё поднимается одним `docker compose` и отдаётся через nginx на порту **8080**.

> ⚠️ Стенды намеренно уязвимы (SQLi, SSTI, SSRF, IDOR, SUID и т.д.). Это учебный
> проект. Не выставляйте его в открытый интернет без изоляции и смены паролей.

## Возможности

- **Главная `/`** — фильтры по году/теме/типу, карточки стендов, запуск тестов.
- **Тесты `/quiz`** — 187 вопросов (radio / checkbox / text / match), проверка на
  сервере, сохранение прогресса в `localStorage`, отчёт об ошибках.
- **Обучение `/learn`** — 11 разделов: конспекты, реальные примеры вывода команд,
  фрагменты `man`/`--help`, формула-рендер (MathJax) и разбор всех заданий.
- **HTTP-стенды** — SSRF, curl/заголовки, debug, X-Forwarded-For + IDOR, SQLi,
  Jinja2 SSTI, крипто, форензика, анализ pcap.
- **SSH-стенды** — поиск SUID-бинарника и поиск файлов по маскам прав.

## Архитектура

```
браузер :8080
   │
   ▼
gateway (nginx) ──► /                   olymp-quiz (Flask): главная, /quiz, /learn, API
   │                /lab/import/         task8-import        — SSRF (validate_url)
   │                /lab/picky/          task9-picky         — curl, метод, UA, cookie, header
   │                /lab/debug/          task10-debug        — debug-страница, скрытые маршруты
   │                /lab/xff-idor/       task12-web-idor-xff — обход по X-Forwarded-For + IDOR
   │                /lab/sqli/           task13-sqli         — обход входа + UNION SELECT
   │                /lab/ssti/           task14-ssti         — Jinja2 SSTI, config
   │                /lab/crypto-lab/     task15-crypto       — RSA/XOR/многослойное декодирование
   │                /lab/forensics-lab/  task16-forensics    — JSON-логи + hex-дамп
   │                /lab/pcap-lab/       task17-pcap         — Wireshark, traffic.pcap
   │                /lab/lfi/            task18-lfi          — Path Traversal
   │                /lab/cmdi/           task19-cmdi         — Command Injection
   │
   └── SSH: :2222 task1-admin (SUID), :2223 task11-findperm (маски прав), пароль student
```

- `gateway/nginx.conf` — маршрутизация: `/` → quiz, `/lab/*` → соответствующий стенд.
- `quiz/` — Flask-приложение (главная, тесты, обучение, `/api/grade`).
- `task*/` — изолированные контейнеры практических стендов.

## Демо на GitHub Pages

Статическая версия (главная, тесты и обучение; проверка ответов в браузере):

**https://cfuser0x11.github.io/vsosh-cyber/**

Собирается скриптом `tools/build_static.py`: Flask рендерит страницы в HTML, а проверка
ответов переносится на клиент (без `/api/grade`). Практические стенды на Pages
недоступны — они запускаются только через self-host Docker.

## Быстрый старт

Требуется Docker 24+ и Docker Compose v2.

```bash
git clone https://github.com/cfuser0x11/vsosh-cyber.git
cd vsosh-cyber
docker compose up -d --build
```

Открыть <http://localhost:8080>.

Пересборка только приложения после правок:

```bash
docker compose up -d --build olymp-quiz
```

Остановить / удалить:

```bash
docker compose down
```

## Порты

| Порт | Сервис | Назначение |
|---|---|---|
| 8080 | gateway (nginx) | весь сайт: `/`, `/quiz`, `/learn`, `/lab/*` |
| 2222 | task1-admin | SSH-стенд «SUID» (пользователь `student`) |
| 2223 | task11-findperm | SSH-стенд «маски прав» (пользователь `student`) |

## Селфхост полного сайта

1. **Сервер / VPS** с публичным IP и Docker. Откройте порты `8080`, `2222`, `2223`
   (или только `8080` и проксируйте SSH-порты отдельно, если нужно).
2. Клонируйте репозиторий и поднимите стек:

   ```bash
   git clone https://github.com/cfuser0x11/vsosh-cyber.git /opt/vsosh-cyber
   cd /opt/vsosh-cyber
   docker compose up -d --build
   ```

3. Проверка:

   ```bash
   curl -I http://127.0.0.1:8080/
   curl -s http://127.0.0.1:8080/api/last_attempt
   ```

4. **HTTPS через reverse proxy** (пример для nginx на хосте):

   ```nginx
   server {
     listen 80;
     server_name cyber.example.com;

     location / {
       proxy_pass http://127.0.0.1:8080;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
     }
   }
   ```

   TLS можно выпустить через `certbot`, либо использовать Caddy/Traefik.

5. **Доступ к SSH-стендам** снаружи — пробросьте порты в `docker-compose.yml`
   (по умолчанию `2222:22` и `2223:22`) и подключайтесь:

   ```bash
   ssh student@your-server -p 2222   # пароль: student
   ssh student@your-server -p 2223   # пароль: student
   ```

6. **Пароли.** В учебных образах пользователь `student` создаётся с паролем
   `student` (см. `task1_admin/Dockerfile`, `task11_findperm/Dockerfile`). Для
   публичного стенда смените пароль в соответствующем `Dockerfile` и пересоберите:

   ```dockerfile
   RUN echo "student:СМЕНИТЕ_ПАРОЛЬ" | chpasswd
   ```

7. **Данные.** Результаты последней попытки сохраняются в `quiz/data/last_attempt.json`
   (volume `./quiz/data:/app/data`). Каталог не коммитится, создаётся автоматически.

8. **Автозапуск.** У сервисов стоит `restart: unless-stopped`, поэтому после
   перезагрузки хоста стек поднимется сам.

9. **Обновление:**

   ```bash
   git pull
   docker compose up -d --build
   ```

## SSH-стенды

### `task1-admin` — «Осталось найти» (SUID), порт 2222

```bash
ssh student@localhost -p 2222    # пароль: student
cat /flag.txt                    # отказ: файл root с правами 0400
find / -perm -4000 -type f 2>/dev/null
# /usr/local/bin/b64reader — SUID-копия base64, запускается от root
/usr/local/bin/b64reader /flag.txt
```

Цель — найти SUID-бинарник и прочитать защищённый флаг через него.

### `task11-findperm` — «Новогодний инцидент» (маски прав), порт 2223

При входе выводится `/etc/motd` со списком 7 масок. Найдите объекты в `/opt`,
`/var`, `/srv` и сдайте их командой `submit <путь>`.

```bash
ssh student@localhost -p 2223    # пароль: student
find / -perm 0777 2>/dev/null
find / -perm 0333 2>/dev/null
find / -perm 0111 2>/dev/null
find / -perm 0505 2>/dev/null
find / -perm 1777 2>/dev/null    # rwxrwxrwt (sticky)
find / -perm 6711 2>/dev/null    # setuid+setgid+711
find / -perm 0000 2>/dev/null
submit /путь/к/найденному
```

После всех 7 объектов скрипт `submit` выдаёт флаг.

## HTTP-стенды

| Маршрут | Тема | Что отрабатывается |
|---|---|---|
| `/lab/import/` | SSRF | `validate_url()`: схемы http/https, приватные/loopback/mapped IP, DNS rebinding, редиректы |
| `/lab/picky/` | HTTP | `curl -i`, метод POST, `User-Agent`, Cookie, кастомный заголовок |
| `/lab/debug/` | Веб | провокация ошибки, debug-вывод, скрытые маршруты |
| `/lab/xff-idor/` | Веб | обход проверки «локальная сеть» через `X-Forwarded-For`, IDOR по `id` |
| `/lab/sqli/` | SQLi | обход входа и выгрузка через `UNION SELECT` (SQLite) |
| `/lab/ssti/` | SSTI | пробники `{{7*7}}`, чтение `config` Jinja2 |
| `/lab/crypto-lab/` | Крипто | RSA малый `e`, однобайтовый XOR, многослойное декодирование |
| `/lab/forensics-lab/` | Форензика | разбор JSON-лога и hex-дампа |
| `/lab/pcap-lab/` | Сети | `traffic.pcap`: MAC шлюза, DNS, TCP handshake, FTP-пароль, HTTP-флаг |
| `/lab/lfi/` | Веб | Path Traversal: параметр `file`, чтение `/flag.txt` через `../` |
| `/lab/cmdi/` | Веб | Command Injection: внедрение в shell через `;`, `|`, `&&` |

## Маршруты приложения

| Маршрут | Назначение |
|---|---|
| `/` | Главная: фильтры, список стендов, вход в тесты |
| `/quiz` | Тест (`?year=`, `?topic=`, `?sort=`) |
| `/learn` | Обучение: разделы, примеры, разбор заданий |
| `/api/grade` | POST: проверка ответов (summary + details) |
| `/api/last_attempt` | Последняя попытка (JSON) |
| `/edu.png` | фавикон |

Прогресс теста хранится в `localStorage` (`vsosh_answers`). Варианты ответов
перемешиваются детерминированно по `id` вопроса.

## Банк заданий

Вопросы: `quiz/app.py` (`QUESTIONS`) + `quiz/more_questions.py`
(`EXTRA_QUESTIONS`, подключается `QUESTIONS += EXTRA_QUESTIONS`).

```python
{
    "id": "уникальный_id",
    "year": "2025–26",              # один из YEARS
    "topic": "Веб-безопасность",    # одна из TOPICS
    "source": "Муниципальный этап 2025/26",
    "points": 5,
    "type": "radio",                # radio | checkbox | text | match
    "hint": "",
    "prompt": "HTML-текст",
    # radio:   "options": [{"id": "1", "label": "..."}], "answer": "1"
    # checkbox:"options": [...], "answer": ["1", "3"]
    # text:    "placeholder": "...", "answer": "СЛОВО", "case_sensitive": True
    # match:   "left": [...], "right": [...], "answer": {"left_id": "right_id"}
    "explanation": "Разбор ответа",
}
```

Проверка: `text` нормализуется (trim, без пробелов, верхний регистр, если не
`case_sensitive`); `match` требует все пары; `checkbox` — как множество.

Добавление: отредактируйте `quiz/more_questions.py`, затем
`docker compose up -d --build olymp-quiz`.

## CI

`.github/workflows/ci.yml` на каждый push/PR:

1. проверяет синтаксис Python (`py_compile`);
2. валидирует `docker compose config`;
3. собирает все образы (`docker compose build`);
4. запускает `quiz` и делает smoke-тест страниц и `/api/grade`.

## Источники материалов

Подробнее — в [SOURCES.md](SOURCES.md). Кратко:

- Муниципальный этап ВсОШ 2025/26, профиль «Информационная безопасность»
  (теория + практика, 7–8 / 9 / 10–11 классы):
  <https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2025-2026/10-11-klass/>
- Дубликат комплектов в PDF: <https://onlyege.ru/informacionnaya-bezopasnost-municipalnyj-etap-2025-2026-7-11-klassy-teoriya-i-praktika/>
- Сириус, муниципальный этап 2025: <https://siriusolymp.ru/2025/municipal/inf_security>
- Муниципальный этап 2024/25 (10–11): <https://pro-schools.ru/olimpiady/informacionnaya-bezopasnost/municipalnyj-etap-2024-2025/10-11-klass/>

Вопросы тренажёра — авторские вариации по мотивам этих комплектов. PDF-файлы
первоисточников в репозиторий не включены (права на материалы принадлежат
организаторам); скачивайте их по ссылкам выше.

## Стек

Flask (`python:3.12-slim`), nginx (`nginx:alpine`), Ubuntu 24.04 для SSH-стендов,
Google Fonts (Inter, JetBrains Mono, Manrope), MathJax 3 (CDN).

## Лицензия и дисклеймер

Код — для образовательных целей. Все стенды содержат учебные уязвимости и не
предназначены для продакшена. Используйте только на изолированных стендах и в
согласованных учебных мероприятиях.
