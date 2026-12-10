import re as _re
import html as _html

_TYPE_LABEL = {"radio": "один ответ", "checkbox": "несколько", "text": "ввод", "match": "соответствие"}

_LAB_SOLUTION = {
    "lab1": """<ol>
<li>Подключение: <code>ssh student@localhost -p 2222</code> (пароль <code>student</code>).</li>
<li><code>cat /flag.txt</code> — отказ: файл принадлежит root с правами <code>0400</code>.</li>
<li>Ищем SUID: <code>find / -perm -4000 -type f 2>/dev/null</code>.</li>
<li>SUID-бинарник запускается от root — через него читаем <code>/flag.txt</code>.</li>
</ol>""",
    "lab8": """<ol>
<li>Валидация URL: разрешить только схемы <code>http</code>/<code>https</code>.</li>
<li>Резолвить домен и проверять <b>каждый</b> IP: отклонить <code>is_private</code>, <code>is_loopback</code>, <code>is_link_local</code>, <code>is_reserved</code>, <code>not is_global</code>.</li>
<li>Учитывать IPv4-mapped: <code>::ffff:127.0.0.1</code> → смотреть <code>ip.ipv4_mapped</code>.</li>
<li>Запрещать автоматические редиректы (или перепроверять каждый новый адрес).</li>
</ol>""",
    "lab9": """<ol>
<li><code>curl -i http://localhost:8080/lab/picky/</code> — читаем подсказки в теле/заголовках.</li>
<li>Метод: <code>curl -i -X POST ...</code> (если требуется POST).</li>
<li>User-Agent: <code>-A "OlympBrowser/1.0"</code>.</li>
<li>Cookie: <code>-b "role=admin"</code>. Кастомный заголовок: <code>-H "X-Get-Flag: true"</code>.</li>
<li>Собираем всё вместе и получаем флаг в ответе.</li>
</ol>""",
    "lab10": """<ol>
<li>Открыть <code>/lab/debug/</code> и найти параметр, уходящий в ошибку.</li>
<li>Спровоцировать исключение (например, неверный тип/id) — включится debug-страница.</li>
<li>На консоли Werkzeug/Flask виден интерактивный трейс и <b>карта маршрутов</b>.</li>
<li>Перейти на скрытый маршрут и забрать флаг.</li>
</ol>""",
    "lab11": """<ol>
<li><code>find / -perm 0777 2>/dev/null</code>, затем <code>-perm 0333</code>, <code>-perm 0111</code>, <code>-perm 0505</code>.</li>
<li>Sticky+777: <code>find / -perm 1777 2>/dev/null</code> (<code>rwxrwxrwt</code>).</li>
<li>SUID+SGID+711: <code>find / -perm 6711 2>/dev/null</code>.</li>
<li>Нет прав никому: <code>find / -perm 0000 2>/dev/null</code>.</li>
<li>Сдавать: <code>./submit &lt;путь&gt;</code> для каждого из 7 объектов.</li>
</ol>""",
    "lab12": """<ol>
<li>Первый флаг: доступ «только из локальной сети» — обойти заголовком <code>X-Forwarded-For: 127.0.0.1</code>.</li>
<li><code>curl -H "X-Forwarded-For: 127.0.0.1" /lab/xff-idor/factory/gifts</code>.</li>
<li>Второй флаг (IDOR): перебирать <code>/order?id=...</code>, искать заказ администратора (часто id=1 или соседний).</li>
</ol>""",
    "lab13": """<ol>
<li>Обход входа: логин <code>director' -- </code> или <code>' OR '1'='1' -- </code>.</li>
<li>Определить число колонок: <code>' UNION SELECT 1,2,3 -- </code> (добавлять, пока не перестанет падать).</li>
<li>Имена таблиц в SQLite: <code>' UNION SELECT name,2 FROM sqlite_master -- </code>.</li>
<li>Выгрузить флаг: <code>' UNION SELECT flag,2 FROM secrets -- </code>.</li>
</ol>""",
    "lab14": """<ol>
<li>Проверка: <code>?tpl={{7*7}}</code> — если вернулось <code>49</code>, есть SSTI.</li>
<li>Читаем конфиг Jinja2: <code>?tpl={{config}}</code> или <code>{{config.items()}}</code>.</li>
<li>Ищем <code>SECRET_FLAG</code> в выводе конфигурации.</li>
</ol>""",
    "lab15": """<ol>
<li>RSA с <code>e=3</code>: проверить <code>m^3 &lt; n</code>, взять целочисленный кубический корень из <code>c</code>.</li>
<li>XOR: перебрать однобайтовый ключ, искать известный префикс (<code>vsosh{</code>).</li>
<li>Многослойное декодирование: повторять Base64/Hex/ROT, пока не появится текст.</li>
</ol>""",
    "lab16": """<ol>
<li>JSON-лог: найти IP/путь с аномалией (много 500/401, подозрительный User-Agent).</li>
<li>Полезно: <code>jq -r '.ip' access.log | sort | uniq -c | sort -nr | head</code>.</li>
<li>Hex-дамп: конвертировать байты в ASCII (<code>bytes.fromhex(...)</code>), искать скрытую строку.</li>
</ol>""",
    "lab17": """<ol>
<li>Скачать <code>traffic.pcap</code>, открыть в Wireshark.</li>
<li>Шлюз: <code>arp</code> или <code>Statistics → Endpoints</code> (MAC роутера).</li>
<li>DNS-ответ: фильтр <code>dns</code>, смотреть <code>Answers</code>.</li>
<li>TCP handshake: фильтр <code>tcp.flags.syn==1</code>, найти SYN → SYN-ACK → ACK.</li>
<li>Пароль FTP: фильтр <code>ftp</code>, ПКМ → <b>Follow TCP Stream</b> (видно <code>USER</code>/<code>PASS</code>).</li>
<li>HTTP-флаг: <code>http</code> → <b>Export Objects → HTTP</b>.</li>
</ol>""",
    "lab18": """<ol>
<li>Откройте <code>/lab/lfi/</code> и найдите параметр <code>file</code>.</li>
<li>Прочитайте обычный файл: <code>/?file=note.txt</code>.</li>
<li>Выйдите из каталога: <code>/?file=../../flag.txt</code> (или больше <code>../</code>).</li>
<li>Флаг в содержимом ответа. Защита: нормализация пути и проверка, что он внутри базового каталога.</li>
</ol>""",
    "lab19": """<ol>
<li>Откройте <code>/lab/cmdi/</code>, параметр <code>host</code> уходит в shell.</li>
<li>Внедрите команду: <code>/?host=127.0.0.1;cat /flag.txt</code>.</li>
<li>Также работают <code>|</code>, <code>&&</code>, <code>$(cat /flag.txt)</code>.</li>
<li>Защита: не передавать ввод в shell, использовать списки аргументов и валидацию.</li>
</ol>""",
}


def _strip_tags(value: str) -> str:
    return _re.sub(r"<[^>]+>", " ", value or "").replace("&nbsp;", " ")


def _short(value: str, limit: int = 95) -> str:
    text = _re.sub(r"\s+", " ", _strip_tags(value)).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _answer_label(q: dict) -> str:
    t = q.get("type")
    if t in ("radio", "checkbox"):
        labels = {o["id"]: o["label"] for o in q.get("options", [])}
        if t == "radio":
            return _strip_tags(labels.get(q.get("answer"), str(q.get("answer"))))
        return ", ".join(_strip_tags(labels.get(a, str(a))) for a in q.get("answer", []))
    if t == "match":
        lm = {x["id"]: x["label"] for x in q.get("left", [])}
        rm = {x["id"]: x["label"] for x in q.get("right", [])}
        return "; ".join(
            f"{_strip_tags(lm.get(k, k))} → {_strip_tags(rm.get(v, v))}"
            for k, v in q.get("answer", {}).items()
        )
    return _strip_tags(str(q.get("answer", "")))


def _render_task_breakdown(questions, labs) -> str:
    parts = [
        '<p class="qa-intro">Полный разбор вопросов тренажёра: условие, правильный ответ и объяснение. '
        'Сгруппировано по темам. Нажмите на строку, чтобы раскрыть.</p>'
    ]
    order = list(dict.fromkeys(q["topic"] for q in questions))
    for topic in order:
        group = [q for q in questions if q["topic"] == topic]
        parts.append(
            f'<h3>{_html.escape(topic)} <span class="qa-count">{len(group)} заданий</span></h3>'
        )
        for q in group:
            badge = _TYPE_LABEL.get(q.get("type"), q.get("type", ""))
            parts.append(
                '<details class="qa">'
                f'<summary><span class="qa-badge">{badge}</span>'
                f'<span class="qa-q">{_html.escape(_short(q.get("prompt", "")))}</span>'
                f'<span class="qa-src">{_html.escape(q.get("source", ""))} · {q.get("points", 1)} б.</span>'
                '</summary>'
                '<div class="qa-body">'
                f'<div class="qa-prompt">{q.get("prompt", "")}</div>'
                f'<div class="qa-answer"><b>Правильный ответ:</b> {_html.escape(_answer_label(q))}</div>'
                f'<div class="qa-exp"><b>Разбор.</b> {q.get("explanation", "")}</div>'
                '</div></details>'
            )

    if labs:
        parts.append('<h3>Практические стенды — пошаговый разбор</h3>')
        for lab in labs:
            steps = _LAB_SOLUTION.get(lab.get("id"), "")
            eps = _html.escape(lab.get("endpoint", ""))
            parts.append(
                '<details class="qa">'
                f'<summary><span class="qa-badge">{_html.escape(lab.get("kind", "").upper())}</span>'
                f'<span class="qa-q">{_html.escape(lab.get("title", ""))}</span>'
                f'<span class="qa-src">{_html.escape(lab.get("topic", ""))}</span></summary>'
                '<div class="qa-body">'
                f'<div class="qa-prompt">{lab.get("desc", "")}</div>'
                f'<div class="qa-answer"><b>Точка входа:</b> <code>{eps}</code></div>'
                f'<div class="qa-exp">{steps}</div>'
                '</div></details>'
            )
    return "\n".join(parts)


def build_learn_html(base_css: str, questions=None, labs=None) -> str:
    questions = questions or []
    labs = labs or []
    html = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/png" href="/edu.png">
<title>vsosh cyber</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\(', '\\)']] },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }
};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
""" + base_css + r"""
  .learn-wrap { width: 100%; max-width: 1400px; margin: 28px auto 64px; padding: 0 16px; display: block; }
  .side-nav { padding: 14px; position: sticky; top: 20px; display: flex; flex-direction: column; gap: 6px; }
  .side-link { padding: 10px 12px; border-radius: 8px; font-size: 13.8px; color: var(--muted); cursor: pointer; border: 1px solid transparent; transition: 0.15s; }
  .side-link:hover { color: var(--text); background: var(--card-2); }
  .side-link.active { color: var(--text); background: var(--blue-soft); border-color: rgba(124,92,255,0.45); font-weight: 600; }
  .lesson-card { padding: 28px 32px; }
  .lesson-card h2 { margin: 0 0 14px; font-size: 24px; }
  .lesson-card h3 { margin: 24px 0 10px; font-size: 17px; color: var(--blue-text); border-bottom: 1px solid var(--border); padding-bottom: 6px; }
  .lesson-card h4 { margin: 14px 0 6px; font-size: 14.8px; color: var(--text); }
  .lesson-card p { margin: 8px 0 12px; font-size: 14.5px; color: var(--text); }
  .lesson-card ul, .lesson-card ol { margin: 6px 0 14px; padding-left: 22px; }
  .lesson-card li { margin-bottom: 7px; font-size: 14.5px; }
  .lesson-card pre {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 13px 16px;
    overflow-x: auto;
    margin: 10px 0 16px;
  }
  .lesson-card pre code {
    background: transparent;
    border: none;
    padding: 0;
    color: #E6E8EC;
    font-size: 13px;
    line-height: 1.55;
  }
  .lesson-card table { width: 100%; border-collapse: collapse; margin: 10px 0 18px; font-size: 13.8px; }
  .lesson-card th, .lesson-card td { padding: 9px 11px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
  .lesson-card th { color: var(--muted); font-weight: 600; background: var(--card-2); }
  .cheat-box { background: var(--card-2); border: 1px solid var(--border); border-left: 3px solid var(--blue); border-radius: 9px; padding: 14px 16px; margin: 14px 0 18px; font-size: 14px; }
  .warn-box { background: var(--warn-soft); border: 1px solid rgba(245,184,75,0.4); border-left: 3px solid var(--warn); border-radius: 9px; padding: 14px 16px; margin: 14px 0 18px; font-size: 14px; }
  .learn-hero { padding: 30px 32px; margin-bottom: 20px; border-radius: 16px; border: 1px solid rgba(124,92,255,0.4); background: radial-gradient(120% 140% at 0% 0%, rgba(124,92,255,0.22), rgba(23,26,33,0.9) 60%); }
  .learn-hero h2 { margin: 0 0 8px; font-size: 27px; border: 0; padding: 0; }
  .learn-hero p { margin: 0; color: var(--muted); font-size: 15px; max-width: 720px; }
  .stat-row { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px; }
  .stat { background: rgba(124,92,255,0.12); border: 1px solid rgba(124,92,255,0.3); border-radius: 11px; padding: 10px 16px; min-width: 120px; }
  .stat b { font-size: 22px; display: block; line-height: 1.2; }
  .stat span { font-size: 12.5px; color: var(--muted); }
  .syllabus { display: flex; flex-direction: column; gap: 10px; }
  .syl-group { margin: 20px 0 9px; font-size: 11.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); font-weight: 700; }
  .syl-item { display: flex; gap: 16px; padding: 15px 18px; border: 1px solid var(--border); border-radius: 12px; background: var(--card-2); cursor: pointer; transition: 0.15s; align-items: flex-start; }
  .syl-item:hover { border-color: var(--blue-text); transform: translateX(3px); }
  .syl-num { font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 18px; color: var(--blue-text); min-width: 42px; height: 42px; display: flex; align-items: center; justify-content: center; background: var(--blue-soft); border-radius: 10px; }
  .syl-body { flex: 1; min-width: 0; }
  .syl-body h4 { margin: 0 0 3px; font-size: 15.5px; color: var(--text); }
  .syl-body p { margin: 0 0 8px; color: var(--muted); font-size: 13px; line-height: 1.45; }
  .syl-chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .syl-chip { font-size: 11.5px; color: var(--muted); background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 2px 8px; }
  .syl-go { align-self: center; color: var(--blue-text); font-size: 20px; font-weight: 700; }
  .syl-block { margin-top: 24px; }
  .back-btn { display: none; align-items: center; gap: 6px; margin-bottom: 16px; background: var(--card-2); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 14px; font-size: 13.5px; font-weight: 500; cursor: pointer; }
  .back-btn:hover { border-color: var(--blue-text); }
  .tab-actions { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .tab-actions .back-btn { margin-bottom: 0; }
  .tab-actions #linkBtn { display: inline-flex; }
  .out { background: #0b0d12; border: 1px solid var(--border); border-radius: 9px; padding: 12px 14px; margin: 8px 0 16px; overflow-x: auto; }
  .out code { color: #9CDCFE; font-size: 12.5px; white-space: pre; display: block; line-height: 1.5; }
  .out .cmt { color: #6A9955; }
  details.qa { border: 1px solid var(--border); border-radius: 10px; margin: 8px 0; background: var(--card-2); }
  details.qa summary { cursor: pointer; padding: 11px 14px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap; list-style: none; }
  details.qa summary::-webkit-details-marker { display: none; }
  details.qa[open] { border-color: rgba(124,92,255,0.45); }
  .qa-badge { font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; background: var(--blue-soft); color: var(--blue-text); padding: 2px 8px; border-radius: 6px; white-space: nowrap; }
  .qa-q { flex: 1; font-size: 14px; min-width: 180px; }
  .qa-src { font-size: 12px; color: var(--muted); }
  .qa-body { padding: 0 14px 14px; }
  .qa-prompt { font-size: 14px; margin-bottom: 10px; }
  .qa-answer { background: var(--green-soft); border: 1px solid rgba(61,214,140,0.35); border-radius: 8px; padding: 9px 12px; font-size: 13.8px; margin-bottom: 8px; }
  .qa-exp { font-size: 13.5px; color: var(--muted); }
  .qa-count { font-size: 12px; color: var(--muted); font-weight: 400; margin-left: 8px; }
  .qa-intro { color: var(--muted); font-size: 14px; margin-bottom: 10px; }
  @media (max-width: 860px) { .learn-wrap { padding: 0 12px; } }
  @media (max-width: 720px) {
    .lesson-card { padding: 18px 16px; }
    .learn-hero { padding: 22px 18px; }
    .learn-hero h2 { font-size: 22px; }
    .syl-item { gap: 12px; padding: 13px 14px; }
    .syl-num { min-width: 36px; height: 36px; font-size: 16px; }
    .lesson-card table { display: block; overflow-x: auto; }
    .lesson-card th, .lesson-card td { white-space: nowrap; }
    .info-pop { max-width: calc(100vw - 32px); }
  }
</style>
</head>
<body>
<header class="site-header">
  <div style="display:flex; align-items:center; gap:12px;">
    <a class="brand-link" href="/" aria-label="На главную"><svg class="brand-logo" viewBox="0 0 172 42" role="img" aria-label="vs{}sh cyber"><text x="0" y="24" font-family="'JetBrains Mono', ui-monospace, monospace" font-size="24" font-weight="700" fill="#E6E8EC">vs<tspan fill="#7C5CFF">{</tspan><tspan fill="#3DD68C">}</tspan><tspan fill="#E6E8EC">sh</tspan></text><text x="1" y="37" font-family="'JetBrains Mono', monospace" font-size="7.5" letter-spacing="4.5" fill="#9AA1AE">CYBER</text></svg></a>
  </div>
  <div style="display:flex; gap:10px;">
    <a class="btn-ghost" href="/">Меню</a>
  </div>
</header>

<main class="learn-wrap">
  <section class="card lesson-card">
    <div class="tab-actions">
      <button class="back-btn" id="backBtn" onclick="goTab('home')">&larr; Все разделы</button>
      <button class="back-btn" id="linkBtn" onclick="copyTabLink()">Скопировать ссылку</button>
    </div>
    <!-- TAB 0: HOME / LANDING -->
    <div id="tab-home" class="tab-pane">
      <div class="learn-hero">
        <h2>База знаний ВсОШ ИБ</h2>
        <p>Разборы тем с реальными примерами вывода команд, а также пошаговые решения задач муниципального этапа и практических стендов.</p>
        <div class="stat-row">
          <div class="stat"><b>{{QCOUNT}}</b><span>заданий с разбором</span></div>
          <div class="stat"><b>{{LABCOUNT}}</b><span>практических стендов</span></div>
          <div class="stat"><b>11</b><span>тем с конспектами</span></div>
        </div>
      </div>

      <h3>Разделы</h3>

      <div class="syl-group">Теория</div>
      <div class="syllabus">
        <div class="syl-item" onclick="goTab('net')">
          <div class="syl-num">01</div>
          <div class="syl-body">
            <h4>Сети и протоколы</h4>
            <p>Модель OSI и стек TCP/IP, TCP/UDP, порты, подсети и подсчёт хостов, ARP/DNS/DHCP, анализ трафика.</p>
            <div class="syl-chips"><span class="syl-chip">OSI</span><span class="syl-chip">TCP/UDP</span><span class="syl-chip">порты</span><span class="syl-chip">подсети</span><span class="syl-chip">Wireshark</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('crypto')">
          <div class="syl-num">02</div>
          <div class="syl-body">
            <h4>Криптография и кодировки</h4>
            <p>Симметрия и асимметрия, RSA и малый e, хэши и хранение паролей, Base64/hex/XOR, гаммирование, ручные шифры.</p>
            <div class="syl-chips"><span class="syl-chip">RSA</span><span class="syl-chip">хэши</span><span class="syl-chip">Base64</span><span class="syl-chip">XOR</span><span class="syl-chip">гамма</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('base')">
          <div class="syl-num">03</div>
          <div class="syl-body">
            <h4>Основы ИБ и 152-ФЗ</h4>
            <p>Триада ЦИД, идентификация/аутентификация/авторизация, модели DAC/MAC/RBAC, термины 152-ФЗ, фишинг и пароли.</p>
            <div class="syl-chips"><span class="syl-chip">ЦИД</span><span class="syl-chip">ИИА</span><span class="syl-chip">Доступ</span><span class="syl-chip">ПДн</span><span class="syl-chip">фишинг</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('linux')">
          <div class="syl-num">04</div>
          <div class="syl-body">
            <h4>Linux, СЗИ и MITRE</h4>
            <p>Права и спецбиты, SUID/SGID/sticky, повышение привилегий, iptables, классы СЗИ и тактики MITRE ATT&amp;CK.</p>
            <div class="syl-chips"><span class="syl-chip">права</span><span class="syl-chip">SUID</span><span class="syl-chip">iptables</span><span class="syl-chip">privesc</span><span class="syl-chip">MITRE</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('web')">
          <div class="syl-num">05</div>
          <div class="syl-body">
            <h4>Веб и форензика</h4>
            <p>SQLi, SSTI, SSRF, IDOR, XSS, CSRF, cookie-флаги, JWT; LSB-стеганография, magic bytes, логи и EXIF.</p>
            <div class="syl-chips"><span class="syl-chip">SQLi</span><span class="syl-chip">SSTI</span><span class="syl-chip">SSRF</span><span class="syl-chip">XSS/CSRF</span><span class="syl-chip">LSB</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
      </div>

      <div class="syl-group">Инструменты и навыки</div>
      <div class="syllabus">
        <div class="syl-item" onclick="goTab('rev')">
          <div class="syl-num">06</div>
          <div class="syl-body">
            <h4>Ghidra, C и Pwn</h4>
            <p>Разбор бинарника, декомпилятор и XREFs, указатели и little-endian, переполнение буфера, format string, checksec.</p>
            <div class="syl-chips"><span class="syl-chip">Ghidra</span><span class="syl-chip">C</span><span class="syl-chip">buffer overflow</span><span class="syl-chip">checksec</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('langs')">
          <div class="syl-num">07</div>
          <div class="syl-body">
            <h4>Python 3</h4>
            <p>Байты и <code>struct</code>, кодировки, XOR и частотный анализ, RSA, requests и pwntools.</p>
            <div class="syl-chips"><span class="syl-chip">struct</span><span class="syl-chip">bytes</span><span class="syl-chip">RSA</span><span class="syl-chip">requests</span><span class="syl-chip">pwntools</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('cli')">
          <div class="syl-num">08</div>
          <div class="syl-body">
            <h4>find, grep, curl</h4>
            <p>Поиск файлов и прав, <code>-perm</code> и SUID, фильтрация логов и конвейеры, HTTP-запросы и обходы из консоли.</p>
            <div class="syl-chips"><span class="syl-chip">find</span><span class="syl-chip">grep</span><span class="syl-chip">curl</span><span class="syl-chip">pipes</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('pwsh')">
          <div class="syl-num">09</div>
          <div class="syl-body">
            <h4>PowerShell</h4>
            <p><code>Get-Content</code>, <code>Select-String</code>, разбор JSON-логов объектами, <code>Get-WinEvent</code>, <code>Invoke-WebRequest</code>.</p>
            <div class="syl-chips"><span class="syl-chip">Get-Content</span><span class="syl-chip">Select-String</span><span class="syl-chip">Get-WinEvent</span><span class="syl-chip">IWR</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('tools')">
          <div class="syl-num">10</div>
          <div class="syl-body">
            <h4>Программы и утилиты</h4>
            <p>Справочник CTF-стека: Wireshark, tcpdump, nmap, binwalk, exiftool, zsteg, Volatility, Ghidra, GDB.</p>
            <div class="syl-chips"><span class="syl-chip">Wireshark</span><span class="syl-chip">nmap</span><span class="syl-chip">binwalk</span><span class="syl-chip">zsteg</span><span class="syl-chip">Ghidra</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
      </div>

      <div class="syl-group">Экзамен и практика</div>
      <div class="syllabus">
        <div class="syl-item" onclick="goTab('format')">
          <div class="syl-num">11</div>
          <div class="syl-body">
            <h4>Формат олимпиады 2025/26</h4>
            <p>Проектный тур Red/Blue Team (150 слов, MITRE ATT&amp;CK) и реальные CTF-задания прошлого года по категориям.</p>
            <div class="syl-chips"><span class="syl-chip">Red/Blue Team</span><span class="syl-chip">MITRE</span><span class="syl-chip">crypto</span><span class="syl-chip">web</span><span class="syl-chip">forensics</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
        <div class="syl-item" onclick="goTab('tasks')">
          <div class="syl-num">12</div>
          <div class="syl-body">
            <h4>Разбор всех заданий</h4>
            <p>Условие, правильный ответ и объяснение к каждому вопросу тренажёра и к каждому практическому стенду.</p>
            <div class="syl-chips"><span class="syl-chip">{{QCOUNT}} вопросов</span><span class="syl-chip">{{LABCOUNT}} стендов</span><span class="syl-chip">пошаговые решения</span></div>
          </div>
          <div class="syl-go">→</div>
        </div>
      </div>
    </div>

    <!-- TAB 1: NETWORKS -->
    <div id="tab-net" class="tab-pane" style="display:none;">
      <h2>1. Сети и протоколы — полный разбор</h2>
      <p>На ВсОШ по ИБ сети проверяются сразу в трёх форматах: сопоставление протоколов, особенности парсинга IP-адресов и анализ дампов трафика (<code>.pcap</code>).</p>

      <h3>Модель OSI и стек TCP/IP</h3>
      <table>
        <tr><th>Уровень OSI</th><th>Единица данных</th><th>Протоколы и суть</th></tr>
        <tr><td>7–5. Прикладной / Сеансовый</td><td>Данные</td><td>HTTP/HTTPS, FTP, SSH, DNS, DHCP, SMTP, LDAP, RADIUS, Kerberos</td></tr>
        <tr><td>4. Транспортный</td><td>Сегмент / Дейтаграмма</td><td><b>TCP</b> (надёжный, 3-way handshake, порты) и <b>UDP</b> (быстрый без установки соединения)</td></tr>
        <tr><td>3. Сетевой</td><td>Пакет</td><td><b>IPv4 / IPv6</b>, <b>ICMP</b> (<code>ping</code>, ошибки), <b>BGP</b> / OSPF (маршрутизация)</td></tr>
        <tr><td>2. Канальный</td><td>Кадр (Frame)</td><td>Ethernet (MAC-адреса), <b>ARP</b> (IP→MAC), <b>STP</b> (устранение петель), VLAN (802.1Q)</td></tr>
        <tr><td>1. Физический</td><td>Бит</td><td>Кабель, Wi-Fi радиосигнал, оптоволокно</td></tr>
      </table>

      <h3>TCP 3-Way Handshake и флаги</h3>
      <ul>
        <li><b>Установка соединения:</b> Клиент шлёт <code>SYN</code> → Сервер отвечает <code>SYN, ACK</code> → Клиент подтверждает <code>ACK</code>. (В задаче №7 2023–24 именно номер третьего пакета <code>ACK</code> считается моментом установления соединения!).</li>
        <li><b>Завершение:</b> <code>FIN, ACK</code> ↔ <code>ACK</code> / <code>FIN, ACK</code>, либо экстренный сброс <code>RST</code>.</li>
      </ul>

      <h3>Ключевые служебные протоколы (частые вопросы на соответствие)</h3>
      <table>
        <tr><th>Протокол</th><th>Порт / Уровень</th><th>Зачем нужен</th></tr>
        <tr><td><b>ARP</b></td><td>L2/L3 (без порта)</td><td>Определяет <b>MAC-адрес</b> устройства в <b>локальной сети</b> по известному IP (широковещательный запрос).</td></tr>
        <tr><td><b>DHCP</b></td><td>UDP 67 / 68</td><td>Автоматическая выдача IP, маски, шлюза, DNS. Процесс <b>DORA</b>: Discover → Offer → Request → Acknowledge.</td></tr>
        <tr><td><b>DNS</b></td><td>UDP/TCP 53</td><td>Преобразование доменного имени в IP и обратно. Записи: <code>A</code> (IPv4), <code>AAAA</code> (IPv6), <code>MX</code> (почта), <code>TXT</code> (проверки/ключи), <code>PTR</code> (IP→домен).</td></tr>
        <tr><td><b>STP</b></td><td>L2 (коммутаторы)</td><td>Spanning Tree Protocol — строит остовное дерево и <b>блокирует избыточные линки</b>, предотвращая петли (широковещательный шторм).</td></tr>
        <tr><td><b>BGP</b></td><td>TCP 179</td><td>Border Gateway Protocol — обмен маршрутами между <b>автономными системами (AS)</b> в Интернете.</td></tr>
        <tr><td><b>ICMP</b></td><td>L3 (без порта)</td><td>Управляющие и диагностические сообщения (Echo Request/Reply в <code>ping</code>, TTL exceeded в <code>traceroute</code>).</td></tr>
        <tr><td><b>RADIUS</b></td><td>UDP 1812/1813</td><td>Протокол <b>AAA</b> (Authentication, Authorization, Accounting) для учёта и доступа к сетям (Wi-Fi, VPN, провайдеры).</td></tr>
        <tr><td><b>Kerberos</b></td><td>TCP/UDP 88</td><td>Сетевая аутентификация на <b>симметричной криптографии и билетах</b> (TGT/TGS, стандарт в Active Directory).</td></tr>
        <tr><td><b>LDAP</b></td><td>TCP 389 / 636</td><td>Доступ к иерархическим каталогам (учётные записи, группы, структура домена).</td></tr>
        <tr><td><b>FTP</b></td><td>TCP 21 (cmd), 20 (data)</td><td>Передача файлов (нешифрованная: логин <code>USER</code> и пароль <code>PASS</code> видны в Wireshark открытым текстом).</td></tr>
        <tr><td><b>SSH / SFTP</b></td><td>TCP 22</td><td>Защищённый удалённый доступ к консоли и передача файлов поверх SSH.</td></tr>
        <tr><td><b>SMTP</b></td><td>TCP 25 / 587 / 465</td><td>Отправка почты (25 — relay, 587 — submission с STARTTLS, 465 — SMTPS).</td></tr>
        <tr><td><b>POP3</b></td><td>TCP 110 / 995</td><td>Получение почты со скачиванием на клиент (995 — POP3S).</td></tr>
        <tr><td><b>IMAP</b></td><td>TCP 143 / 993</td><td>Доступ к почтовым ящикам с синхронизацией (993 — IMAPS).</td></tr>
        <tr><td><b>MySQL</b></td><td>TCP 3306</td><td>СУБД MySQL/MariaDB (частый объект SQLi-задач).</td></tr>
        <tr><td><b>RDP</b></td><td>TCP 3389</td><td>Удалённый рабочий стол Windows.</td></tr>
        <tr><td><b>SNMP</b></td><td>UDP 161 / 162</td><td>Управление сетевыми устройствами и сбор статистики (162 — traps).</td></tr>
        <tr><td><b>NTP</b></td><td>UDP 123</td><td>Синхронизация времени.</td></tr>
      </table>

      <div class="warn-box">
        <b>Критическая ловушка: парсинг IP (<code>inet_aton</code> vs <code>inet_pton</code>)</b><br>
        Функция <code>inet_aton()</code> в Unix/C принимает не только <code>A.B.C.D</code>, но и:<br>
        • Hex-октеты: <code>0x7f.0.0.0x001</code> (= <code>127.0.0.1</code>)<br>
        • Восьмеричные октеты: <code>0177.0.0.1</code> (= <code>127.0.0.1</code>)<br>
        • Одно 32-битное целое: <code>2130706433</code> (= <code>0x7f000001</code> = <code>127.0.0.1</code>)<br>
        • Сокращения: <code>127.1</code> (= <code>127.0.0.1</code>)<br>
        Но отклоняет любой октет &gt; 255 (<code>100.200.156.256</code> — невалидно).<br>
        Для IPv6 <code>inet_pton(AF_INET6, ...)</code> принимает 8 групп по 16 бит или сокращение <code>::</code> (<code>::1</code>, <code>fe80::1</code>, IPv4-mapped <code>::ffff:127.0.0.1</code>). Строка <code>12:34:56:78:90:ab</code> — это <b>MAC-адрес</b> (6 октетов), не IPv6!
      </div>

      <h3>Пример вывода: диагностика сети</h3>
      <div class="out"><code>$ ip -br a
lo      UNKNOWN   127.0.0.1/8 ::1/128
eth0    UP        192.168.1.24/24 fe80::1c2b:3dff:fe4e:5a60/64

$ ip route
default via 192.168.1.1 dev eth0
192.168.1.0/24 dev eth0 proto kernel scope link src 192.168.1.24

$ ping -c 2 8.8.8.8
64 bytes from 8.8.8.8: icmp_seq=1 ttl=115 time=14.2 ms
64 bytes from 8.8.8.8: icmp_seq=2 ttl=115 time=13.9 ms
2 packets transmitted, 2 received, 0% packet loss</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>/24</code> — маска 255.255.255.0, адрес хоста <code>192.168.1.24</code>;
        строка <code>default via 192.168.1.1</code> — шлюз по умолчанию; в <code>ping</code>
        <code>ttl</code> уменьшается на каждом маршрутизаторе, а <code>0% packet loss</code> — хост
        доступен. <code>lo</code> — loopback (<code>127.0.0.1</code>).
      </div>

      <h3>Подсети IPv4: быстрый расчёт</h3>
      <ul>
        <li><b>Hosts в подсети:</b> <code>2^(32 − маска) − 2</code> (минус адрес сети и broadcast). Пример: /27 → 2^5 − 2 = <b>30</b>; /28 → <b>14</b>; /26 → <b>62</b>; /25 → <b>126</b>.</li>
        <li><b>Шаг блоков</b> в последнем октете: /25 → 128, /26 → 64, /27 → 32, /28 → 16, /29 → 8, /30 → 4. Адреса из разных блоков — <b>разные подсети</b>.</li>
        <li><b>/22</b> меняет третий октет блоками по 4: <code>10.10.4.0/22</code> → <code>10.10.4.0–10.10.7.255</code>, broadcast <code>10.10.7.255</code>.</li>
        <li><b>Частные (RFC 1918):</b> <code>10.0.0.0/8</code>, <code>172.16.0.0/12</code> (172.16–172.31), <code>192.168.0.0/16</code>. Адреса <code>172.32.x.x</code> и <code>192.167.x.x</code> — уже <b>публичные</b>.</li>
      </ul>

      <h3>Подсказка по Wireshark для олимпиады</h3>
      <ul>
        <li><code>ftp || http</code> — фильтрация открытых протоколов; ПКМ по пакету → <b>Follow → TCP Stream</b> покажет весь диалог.</li>
        <li><code>File → Export Objects → HTTP</code> — мгновенно выгружает все переданные по HTTP файлы.</li>
        <li><code>arp</code> / <code>dhcp</code> / <code>dns</code> — быстро находит шлюз, выданные IP и разрешённые домены.</li>
      </ul>
      <a class="btn-primary" href="/quiz?topic=Сети+и+протоколы">Тренировать: Сети и протоколы &rsaquo;</a>
    </div>

    <!-- TAB 2: CRYPTO -->
    <div id="tab-crypto" class="tab-pane" style="display:none;">
      <h2>2. Криптография и кодировки — полный разбор</h2>

      <h3>Симметричное vs Асимметричное шифрование</h3>
      <table>
        <tr><th>Критерий</th><th>Симметричное (AES, ChaCha20, Кузнечик)</th><th>Асимметричное (RSA, ECC)</th></tr>
        <tr><td>Ключи</td><td>Один общий секретный ключ</td><td>Пара: открытый (public) + закрытый (private)</td></tr>
        <tr><td>Скорость</td><td>Очень быстрое (гигабайты/с)</td><td>Медленное (в сотни раз медленнее)</td></tr>
        <tr><td>Применение</td><td>Шифрование трафика, файлов, дисков</td><td>Обмен сеансовым ключом, <b>ЭЦП (цифровая подпись)</b></td></tr>
      </table>

      <div class="cheat-box">
        <b>Золотое правило ЭЦП vs Шифрования:</b><br>
        • <b>При шифровании:</b> шифруют <b>открытым</b> ключом получателя, расшифровывают <b>закрытым</b> ключом получателя.<br>
        • <b>При цифровой подписи (ЭЦП):</b> подписывают <b>своим закрытым</b> ключом, а проверяют <b>открытым</b> ключом отправителя.
      </div>

      <h3>Хэш-функции (SHA-256, MD5, Стрибог)</h3>
      <ul>
        <li><b>Односторонность:</b> по хэшу $H(m)$ нельзя восстановить сообщение $m$.</li>
        <li><b>Контроль целостности:</b> идеально для проверки неизменности статичных файлов.</li>
        <li><b>Лавинный эффект:</b> изменение даже 1 бита на входе меняет ~50% бит на выходе.</li>
        <li><b>Коллизия:</b> два разных входа $m_1 \neq m_2$ дают $H(m_1) = H(m_2)$. Цель атакующего при поиске коллизии — <b>подмена информации</b> (подсунуть другой файл под старый хэш).</li>
      </ul>

      <h3>RSA на олимпиадах (математика и атаки)</h3>
      <ul>
        <li><b>Базовые формулы:</b> $n = p \cdot q$, функция Эйлера $\varphi(n) = (p-1)(q-1)$, $d \equiv e^{-1} \pmod{\varphi(n)}$. Шифрование: $c = m^e \bmod n$. Расшифрование: $m = c^d \bmod n$.</li>
        <li><b>Атака малого $e$ (без padding):</b> если $e = 3$ и сообщение короткое ($m^3 < n$), модуль $n$ вообще не срабатывает! Тогда $c = m^3$, и достаточно взять целочисленный корень 3-й степени (бинарным поиском в Python).</li>
        <li><b>Атака факторизации:</b> если $n$ маленькое или $p$ и $q$ близки (метод Ферма), $n$ раскладывается на $p, q$, вычисляется $\varphi(n)$ и $d = \text{inverse}(e, \varphi(n))$.</li>
      </ul>

      <h3>Кодировки и ручные шифры</h3>
      <ul>
        <li><b>Base64:</b> алфавит <code>A-Z</code> (0..25), <code>a-z</code> (26..51), <code>0-9</code> (52..61), <code>+</code> (62), <code>/</code> (63). Каждые 3 байта (24 бита) режутся на 4 группы по 6 бит. Символ <code>=</code> в конце дополняет до кратности 4.</li>
        <li><b>Base32:</b> только <code>A-Z</code> и <code>2-7</code> + <code>=</code> (группы по 5 бит).</li>
        <li><b>Base16 (Hex):</b> символы <code>0-9A-F</code>, 1 байт = 2 символа.</li>
        <li><b>Гаммирование:</b> $C_i = (M_i + K_{i \bmod L}) \bmod |\Sigma|$ (или побитовый XOR $C_i = M_i \oplus K_i$). Расшифрование: вычитаем ключ по модулю алфавита (или снова делаем XOR).</li>
        <li><b>Композиции числа $n$:</b> число способов представить длину слова $n$ в виде суммы положительных чисел с учётом порядка равно $2^{n-1}$.</li>
      </ul>
      <h3>Пример вывода: кодировки и RSA в консоли</h3>
      <div class="out"><code>$ echo -n "Flag" | base64
RmxhZw==
$ echo -n "RmxhZw==" | base64 -d
Flag

$ printf 'Hi' | xxd -p
4869

$ python3 -c "print(61*53, (61-1)*(53-1))"
3233 3120</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>-n</code> у <code>echo</code> убирает перевод строки — иначе Base64
        считается от другого входа. <code>base64 -d</code> — декодирование. <code>xxd -p</code>
        печатает hex: 0x48 = 'H', 0x69 = 'i'. В RSA <code>n = p·q = 3233</code>,
        <code>φ(n) = (p−1)(q−1) = 3120</code>.
      </div>

      <h3>Хэши, пароли и padding</h3>
      <ul>
        <li><b>Хэш ≠ шифрование:</b> хэш необратим (SHA-256, Стрибог), шифрование обратимо ключом. Хэш — для целостности и хранения паролей.</li>
        <li><b>Хранение паролей:</b> только <b>соль + медленный адаптивный хэш</b> (<code>bcrypt</code>, <code>argon2</code>, <code>scrypt</code>). Нельзя хранить пароли в открытом виде, обратимо шифровать или использовать быстрый <code>MD5</code> без соли.</li>
        <li><b>Padding</b> в блочных шифрах дополняет сообщение до размера блока (кратного 16 байт для AES). Уязвимость padding-oracle позволяет атаковать CBC по сообщениям об ошибке.</li>
      </ul>

      <h3>Ручные шифры и кодирования (пошагово)</h3>
      <table>
        <tr><th>Метод</th><th>Как считается</th><th>Пример</th></tr>
        <tr><td><b>Hex</b></td><td>1 байт = 2 hex-символа</td><td><code>Hi</code> → <code>48 69</code></td></tr>
        <tr><td><b>XOR</b></td><td><code>C = M ⊕ K</code>, обратимо тем же ключом</td><td><code>0x0F ⊕ 0x41 = 0x4E</code> ('N')</td></tr>
        <tr><td><b>Цезарь</b></td><td>Сдвиг всех букв на k</td><td><code>KHOOR</code> (k=3 назад) → <code>HELLO</code></td></tr>
        <tr><td><b>ROT13</b></td><td>Сдвиг латиницы на 13 (сам себе обратный)</td><td><code>PGS</code> → <code>CTF</code></td></tr>
        <tr><td><b>Гаммирование</b></td><td><code>C = (M + K) mod |Σ|</code></td><td>(20 + 27) mod 32 = 15</td></tr>
      </table>
      <a class="btn-primary" href="/quiz?topic=Криптография+и+кодировки">Тренировать: Криптография &rsaquo;</a>
    </div>

    <!-- TAB 3: BASICS & 152-FZ -->
    <div id="tab-base" class="tab-pane" style="display:none;">
      <h2>3. Основы ИБ и 152-ФЗ — полный разбор</h2>

      <h3>Триада ЦИД (CIA)</h3>
      <ul>
        <li><b>Конфиденциальность</b> — защита от несанкционированного ознакомления/чтения (нарушается при утечке, прослушке, копировании на чужое облако).</li>
        <li><b>Целостность</b> — защита от несанкционированного изменения/искажения (нарушается при подмене записей в БД, модификации файлов).</li>
        <li><b>Доступность</b> — обеспечение своевременного доступа легальным пользователям (нарушается при DDoS, удалении данных атакующим, шифровальщике, блокировке учётных записей).</li>
        <li><i>Важно:</i> если <b>сам владелец</b> данных удалил свою информацию — это <b>не</b> нарушение ИБ.</li>
      </ul>

      <h3>Управление доступом: IAA и модели</h3>
      <table>
        <tr><th>Термин</th><th>Вопрос</th><th>Пример</th></tr>
        <tr><td><b>Идентификация</b></td><td>Кто ты?</td><td>Ввод логина, предъявление ID/номера карты</td></tr>
        <tr><td><b>Аутентификация</b></td><td>Докажи, что это ты</td><td>Проверка пароля, токена, отпечатка пальца</td></tr>
        <tr><td><b>Авторизация</b></td><td>Что тебе разрешено?</td><td>Выдача прав на чтение/запись, ролей администратора</td></tr>
      </table>
      <ul>
        <li><b>Факторы аутентификации:</b> <i>Знание</i> («я знаю» — пароль, PIN, секретный вопрос), <i>Владение</i> («я имею» — смарт-карта, USB-токен, SMS-код), <i>Биометрия</i> («я есть» — лицо, сетчатка, отпечаток, голос). Если используются два <b>разных</b> фактора — это 2FA (двухфакторная).</li>
        <li><b>Модели разграничения доступа:</b>
          <ul>
            <li><b>Дискреционная (DAC):</b> основана на <b>матрице доступа</b> (субъекты × объекты) и списках ACL; владелец объекта сам задаёт права.</li>
            <li><b>Мандатная (MAC):</b> каждому субъекту и объекту присваивается <b>метка секретности</b>; доступ определяется сопоставлением меток.</li>
            <li><b>Ролевая (RBAC):</b> права привязаны к <b>ролям/должностям</b>, а пользователям назначаются роли.</li>
          </ul>
        </li>
      </ul>

      <h3>152-ФЗ «О персональных данных» (ст. 3)</h3>
      <table>
        <tr><th>Термин</th><th>Точное определение</th></tr>
        <tr><td><b>Распространение ПДн</b></td><td>Раскрытие персональных данных <b>неопределённому</b> кругу лиц (публикация в открытом доступе, СМИ).</td></tr>
        <tr><td><b>Предоставление ПДн</b></td><td>Раскрытие персональных данных <b>определённому</b> лицу или определённому кругу лиц.</td></tr>
        <tr><td><b>Блокирование ПДн</b></td><td><b>Временное прекращение</b> обработки (кроме случаев, когда обработка нужна для уточнения ПДн).</td></tr>
        <tr><td><b>Обезличивание ПДн</b></td><td>Действия, после которых без доп. информации <b>невозможно определить принадлежность</b> ПДн конкретному субъекту.</td></tr>
        <tr><td><b>Уничтожение ПДн</b></td><td>Действия, после которых <b>невозможно восстановить</b> содержание ПДн в ИС и/или уничтожаются носители.</td></tr>
      </table>
      <h3>Угрозы, пароли и резервное копирование</h3>
      <ul>
        <li><b>Фишинг</b> — социальная инженерия: поддельные письма/сайты выманивают учётные данные. Признаки: искажённый домен отправителя, срочность/угроза блокировки, подозрительные ссылки, просьба ввести пароль по ссылке.</li>
        <li><b>Безопасное хранение паролей:</b> соль + медленный хэш (<code>bcrypt</code>/<code>argon2</code>); парольная политика, 2FA, менеджер паролей.</li>
        <li><b>Резервное копирование 3-2-1:</b> 3 копии данных, на 2 разных носителях, 1 копия — вне офиса (офсайт).</li>
      </ul>
      <a class="btn-primary" href="/quiz?topic=Основы+ИБ+и+152-ФЗ">Тренировать: Основы ИБ и 152-ФЗ &rsaquo;</a>
    </div>

    <!-- TAB 4: LINUX & SZI & MITRE -->
    <div id="tab-linux" class="tab-pane" style="display:none;">
      <h2>4. Linux, СЗИ и MITRE ATT&amp;CK — полный разбор</h2>

      <h3>Права доступа в Linux</h3>
      <p>Полная восьмеричная маска состоит из 4 цифр: <code>[спецбиты][владелец][группа][остальные]</code>.</p>
      <ul>
        <li>Обычные права: <code>r = 4</code> (чтение), <code>w = 2</code> (запись), <code>x = 1</code> (выполнение / вход в директорию).</li>
        <li>Спецбиты (первая цифра): <b>SUID = 4</b> (запуск с правами владельца, в <code>ls -l</code> это <code>s</code> у владельца), <b>SGID = 2</b> (права группы), <b>Sticky bit = 1</b> (удалять файлы может только их владелец, напр. <code>/tmp</code> с правами <code>1777</code> / <code>rwxrwxrwt</code>).</li>
        <li>Примеры: <code>4755</code> (SUID + rwxr-xr-x), <code>6711</code> (SUID+SGID + 711), <code>0000</code> (запрещено всё всем).</li>
      </ul>

      <h3>Пример вывода: права, SUID и iptables</h3>
      <div class="out"><code>$ ls -l /usr/bin/passwd
-rwsr-xr-x 1 root root 59976 Jan 10 12:00 /usr/bin/passwd
   ^ 's' вместо x у владельца = SUID

$ find / -perm -4000 -type f 2&gt;/dev/null
/usr/bin/passwd
/usr/bin/sudo
/usr/bin/chsh

$ iptables -L OUTPUT -n -v
Chain OUTPUT (policy ACCEPT 120 packets, 15K bytes)
 pkts bytes target prot opt in out source destination</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>rws</code> = SUID (запуск с правами владельца, здесь root).
        <code>-perm -4000</code> ищет файлы с установленным SUID (знак <code>-</code> — «хотя бы этот
        бит»), <code>2&gt;/dev/null</code> скрывает ошибки доступа. Цепочка <code>OUTPUT</code>
        отвечает за исходящий трафик.
      </div>

      <h3>Повышение привилегий (Privilege Escalation)</h3>
      <ol>
        <li>Проверить <code>id</code>, <code>whoami</code>, <code>sudo -l</code> (какие команды можно запускать через sudo без пароля).</li>
        <li>Найти SUID-бинарники: <code>find / -perm -4000 -type f 2&gt;/dev/null</code>.</li>
        <li>Проверить capabilities: <code>getcap -r / 2&gt;/dev/null</code> (например, <code>cap_setuid+ep</code> у python3).</li>
        <li>Посмотреть, как найденный бинарник позволяет прочитать файл или открыть shell (паттерны <b>GTFOBins</b>).</li>
      </ol>

      <h3>Межсетевые экраны (<code>iptables</code>)</h3>
      <ul>
        <li><b>Цепочки:</b> <code>INPUT</code> (входящие на хост), <code>OUTPUT</code> (исходящие с хоста), <code>FORWARD</code> (транзитные через маршрутизатор).</li>
        <li><b>Действия (<code>-j</code>):</b> <code>ACCEPT</code> (пропустить), <code>DROP</code> (молча отбросить), <code>REJECT</code> (отбросить с ответом об ошибке).</li>
        <li><b>Модуль фильтрации по содержимому:</b> <code>iptables -A OUTPUT -m string --string "grinch" --algo bm -j DROP</code>.</li>
      </ul>

      <h3>Классы СЗИ и вредоносное ПО</h3>
      <ul>
        <li><b>DLP</b> — предотвращает утечку секретных данных <b>от легальных пользователей</b> (инсайдеров) за пределы системы.</li>
        <li><b>WAF</b> — Web Application Firewall, фильтрует HTTP-атаки (SQLi, XSS, SSTI) перед веб-сервером.</li>
        <li><b>IDS / IPS</b> — обнаружение (IDS) и предотвращение (IPS) вторжений по сигнатурам и аномалиям трафика.</li>
        <li><b>SIEM</b> — сбор, корреляция и анализ логов безопасности со всей инфраструктуры.</li>
        <li><b>Вредоносы:</b> <i>Сетевой червь</i> (сам размножается по сети), <i>Троян</i> (маскируется под полезную программу), <i>Бэкдор</i> (скрытый обход защиты/аутентификации), <i>Спуфер</i> (подделывает данные или адрес).</li>
      </ul>

      <h3>Матрица MITRE ATT&amp;CK (ключевые тактики)</h3>
      <table>
        <tr><th>Тактика</th><th>Смысл</th><th>Типичный пример</th></tr>
        <tr><td>Initial Access</td><td>Первичное проникновение</td><td>Фишинг, эксплуатация уязвимости публичного веб-сервера</td></tr>
        <tr><td>Execution</td><td>Запуск кода</td><td>Выполнение команд через bash/PowerShell</td></tr>
        <tr><td>Persistence</td><td>Закрепление в системе</td><td>Добавление задачи в <code>cron</code>, запись SSH-ключа в <code>authorized_keys</code></td></tr>
        <tr><td>Privilege Escalation</td><td>Повышение привилегий</td><td>Эксплуатация SUID-бинарника или уязвимости ядра</td></tr>
        <tr><td>Lateral Movement</td><td>Боковое перемещение</td><td>Вход на соседний сервер в сети по найденному SSH-ключу/паролю</td></tr>
        <tr><td>Collection</td><td>Сбор данных</td><td>Упаковка файлов и баз данных в архив перед отправкой</td></tr>
        <tr><td>Command and Control (C2)</td><td>Управление</td><td>Канал связи с сервером злоумышленника</td></tr>
        <tr><td>Exfiltration</td><td>Выгрузка данных</td><td>Отправка архива наружу по HTTP/DNS/FTP</td></tr>
      </table>
      <a class="btn-primary" href="/quiz?topic=Linux,+СЗИ+и+атаки">Тренировать: Linux, СЗИ и атаки &rsaquo;</a>
    </div>

    <!-- TAB 5: WEB & FORENSICS -->
    <div id="tab-web" class="tab-pane" style="display:none;">
      <h2>5. Веб-безопасность и форензика — полный разбор</h2>

      <h3>HTTP-коды состояния и заголовки</h3>
      <ul>
        <li><code>200 OK</code> — успешно; <code>301/302</code> — редирект (смотри заголовок <code>Location</code>); <code>401</code> — нужна аутентификация; <code>403</code> — доступ запрещён; <code>404</code> — не найдено; <code>405</code> — метод не разрешён (напр. нужен POST вместо GET); <code>500</code> — ошибка сервера.</li>
        <li><b>Заголовки, которые часто проверяют:</b> <code>User-Agent</code>, <code>Referer</code>, <code>Cookie</code>, <code>Authorization</code>, <code>X-Forwarded-For</code> / <code>X-Real-IP</code> (подделка IP для обхода проверки «только из локальной сети»).</li>
      </ul>

      <h3>Главные веб-уязвимости на ВсОШ</h3>
      <ul>
        <li><b>SQLi (SQL-инъекция):</b>
          <ul>
            <li>Обход входа: <code>' OR 1=1 -- </code></li>
            <li>Выгрузка данных: <code>' UNION SELECT 1, flag FROM secrets -- </code> (число колонок в <code>UNION</code> должно совпадать с исходным <code>SELECT</code>; в SQLite имена таблиц лежат в <code>sqlite_master</code>).</li>
          </ul>
        </li>
        <li><b>SSTI (шаблонная инъекция):</b> пробники <code>{{7*7}}</code>, <code>${7*7}</code>, <code>#{7*7}</code>. Если на странице вывелось <code>49</code> — шаблонизатор исполняет код! В Flask/Jinja2: <code>{{config}}</code>, <code>{{config.items()}}</code>.</li>
        <li><b>SSRF (Server-Side Request Forgery) и защита от неё (задача SZI):</b>
          <ol>
            <li>Разрешать только схемы <code>http</code> и <code>https</code> (блокировать <code>file://</code>, <code>gopher://</code>).</li>
            <li>Резолвить домен и проверять <b>каждый</b> возвращённый IP (защита от DNS rebinding).</li>
            <li>Для IPv6 проверять <code>ip.ipv4_mapped</code> (чтобы поймать <code>::ffff:127.0.0.1</code>). Отклонять <code>not ip.is_global</code>, <code>is_private</code>, <code>is_loopback</code>, <code>is_link_local</code>, <code>is_reserved</code>.</li>
            <li>Блокировать или перепроверять <code>301/302</code> редиректы (чтобы с внешнего сайта не перенаправило на <code>127.0.0.1</code>).</li>
          </ol>
        </li>
        <li><b>IDOR:</b> прямой доступ к чужим объектам подменой ID (<code>/order?id=103</code>).</li>
        <li><b>Path Traversal:</b> чтение файлов через <code>../../../../etc/passwd</code>.</li>
        <li><b>XSS:</b> <i>отражённый</i> (payload в параметре и сразу в ответе), <i>хранимый</i> (payload сохраняется и выполняется у всех посетителей), <i>DOM-based</i> (в клиентском JS). Защита: экранирование вывода, CSP, <code>HttpOnly</code> для cookie.</li>
        <li><b>CSRF:</b> сторонний сайт заставляет браузер пользователя отправить запрос от его имени. Защита: уникальный <b>CSRF-токен</b>, проверка <code>Origin/Referer</code>, <code>SameSite</code>-cookie.</li>
        <li><b>Cookie-флаги:</b> <code>HttpOnly</code> (недоступна из JS), <code>Secure</code> (только по HTTPS), <code>SameSite=Strict/Lax</code> (ограничение межсайтовых запросов).</li>
        <li><b>JWT</b> = <code>header.payload.signature</code> (Base64URL, разделены точками). Подпись проверяет целостность; алгоритм <code>none</code> и подмена ключа — типовые атаки.</li>
        <li><b>Open Redirect:</b> <code>?next=https://evil.example</code> уводит пользователя на чужой сайт (используется в фишинге).</li>
        <li><b>Command Injection:</b> передача <code>; cat /etc/passwd</code> в параметр, попадающий в shell (<code>os.system</code>, <code>subprocess</code> с <code>shell=True</code>).</li>
      </ul>

      <h3>Пример вывода: HTTP-запрос и обход по IP</h3>
      <div class="out"><code>$ curl -i http://localhost:8080/lab/picky/
HTTP/1.1 200 OK
Server: nginx
Content-Type: text/html; charset=utf-8

$ curl -i -A "OlympBrowser/1.0" -b "role=admin" -H "X-Get-Flag: true" http://localhost:8080/lab/picky/
HTTP/1.1 200 OK
...
vsosh{...}</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> первая строка ответа — <code>HTTP/1.1 200 OK</code> (статус). Заголовки идут
        до пустой строки, далее тело. <code>-A</code> подменяет <code>User-Agent</code>,
        <code>-b</code> — <code>Cookie</code>, <code>-H</code> добавляет произвольный заголовок.
        Так обходят проверки «только из локальной сети» и «особый клиент».
      </div>

      <h3>Форензика и стеганография</h3>
      <ul>
        <li><b>LSB-стеганография:</b> замена младшего бита (Least Significant Bit) каждого цветового канала. Ёмкость RGB-картинки: <code>(W × H × 3) / 8</code> байт (символов). Для видео: умножаем на число кадров (<code>fps × секунды</code>).</li>
        <li><b>ЦВЗ (цифровые водяные знаки)</b> — это метод стеганографии.</li>
        <li><b>EXIF</b> — метаданные фото: модель камеры, дата/время съёмки, параметры, GPS-координаты (<code>exiftool</code>).</li>
        <li><b>Журналы Windows:</b> Event ID <code>4624</code>/<code>4625</code> — успешный/неудачный вход, <code>4688</code> — запуск процесса, <code>4104</code> — блок PowerShell, <code>1102</code> — очистка журнала.</li>
        <li><b>Сигнатуры файлов (Magic Bytes):</b> <code>50 4B 03 04</code> (ZIP/DOCX/APK), <code>89 50 4E 47</code> (PNG), <code>FF D8 FF</code> (JPEG), <code>25 50 44 46</code> (PDF), <code>7F 45 4C 46</code> (ELF), <code>4D 5A</code> (EXE/PE).</li>
        <li><b>Разбор кастомных форматов (как PRZ1):</b> всегда проверяй, не осталось ли «лишних» байт между концом одной записи и началом следующей (по смещению и длине), или после конца последней структуры!</li>
      </ul>
      <div style="display:flex; gap:10px; flex-wrap:wrap;">
        <a class="btn-primary" href="/quiz?topic=Веб-безопасность">Тренировать: Веб &rsaquo;</a>
        <a class="btn-ghost" href="/quiz?topic=Форензика+и+стеганография">Тренировать: Форензика &rsaquo;</a>
      </div>
    </div>

    <!-- TAB 6: GHIDRA, C, PWN -->
    <div id="tab-rev" class="tab-pane" style="display:none;">
      <h2>6. Ghidra, язык C и Pwn — подробный мануал</h2>

      <h3>Пример вывода: разведка бинарника</h3>
      <div class="out"><code>$ file task
task: ELF 64-bit LSB pie executable, x86-64, dynamically linked, stripped

$ strings task | grep -iE "correct|flag|password"
Enter password:
Correct!

$ checksec --file=task
    Arch:     amd64-64-little
    RELRO:    Full RELRO
    Stack:    Canary found
    NX:       NX enabled
    PIE:      PIE enabled</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>ELF 64-bit ... stripped</code> — Linux-бинарник без отладочных имён;
        <code>PIE</code> — случайный базовый адрес; <code>Canary found</code> — есть канарейка;
        <code>NX enabled</code> — стек не исполняется. Строки <code>Enter password:</code> и
        <code>Correct!</code> подсказывают, где искать проверку в Ghidra.
      </div>

      <h3>Пошаговый разбор бинарника (ELF/EXE) в Ghidra</h3>
      <ol>
        <li><b>Разведка до Ghidra:</b> в терминале выполни <code>file task</code> (узнаешь 32/64-bit, ELF/PE, stripped или нет), <code>strings task | grep -iE "flag|vsosh|pass"</code>, <code>checksec --file=task</code>.</li>
        <li><b>Импорт и анализ:</b> перетащи файл в Ghidra → открой в CodeBrowser → на вопрос <i>Analyze?</i> жми <b>Yes → Analyze</b> (галочки можно оставить по умолчанию).</li>
        <li><b>Поиск точки входа через строки:</b> <code>Window → Defined Strings</code>. Ищи строки успеха/ошибки (<code>"Correct!"</code>, <code>"Access denied"</code>, <code>"Enter password:"</code>). Двойной клик по строке переносит к её адресу в памяти.</li>
        <li><b>Переход к логике через XREFs:</b> выдели метку строки и нажми <code>Ctrl + Shift + F</code> (или посмотри справа от строки серый комментарий <code>XREF[1]: FUN_004011a0</code>). Клик по ссылке переносит прямо в функцию проверки.</li>
        <li><b>Работа в Decompiler (<code>Ctrl + E</code>):</b>
          <ul>
            <li>Наведи на <code>FUN_004011a0</code> или <code>local_28</code> и нажми <code>L</code> — переименуй в <code>check_password</code>, <code>user_input</code>.</li>
            <li>Нажми <code>T</code> на переменной, чтобы сменить тип (например, <code>undefined8</code> → <code>char *</code> или <code>char[32]</code>) — код сразу станет читаемым.</li>
            <li>Если нужно обойти проверку и пропатчить байт (например, <code>JNZ</code> на <code>JZ</code>), выдели инструкцию в Listing и нажми <code>Ctrl + Shift + G</code>.</li>
          </ul>
        </li>
      </ol>

      <table>
        <tr><th>Горячая клавиша</th><th>Команда</th><th>Что делает</th></tr>
        <tr><td><code>Ctrl + Shift + F</code></td><td>Find References</td><td>Показывает все XREFs (кто обращается к строке/функции)</td></tr>
        <tr><td><code>L</code></td><td>Rename</td><td>Переименовать функцию, переменную или метку</td></tr>
        <tr><td><code>T</code></td><td>Set Data Type</td><td>Задать тип данных (<code>int</code>, <code>char *</code>, массив, структура)</td></tr>
        <tr><td><code>Ctrl + E</code></td><td>Decompiler</td><td>Переключиться в окно псевдо-Си</td></tr>
        <tr><td><code>G</code></td><td>Go To</td><td>Перейти к конкретному адресу или имени функции</td></tr>
        <tr><td><code>S</code></td><td>Search Memory</td><td>Поиск последовательности байтов или ASCII-текста</td></tr>
        <tr><td><code>Alt + &larr; / &rarr;</code></td><td>History</td><td>Навигация назад/вперёд по истории переходов</td></tr>
        <tr><td><code>Ctrl + Shift + G</code></td><td>Patch Instruction</td><td>Изменить ассемблерную инструкцию прямо в файле</td></tr>
      </table>

      <h3>Язык C для реверса и Pwn: что нужно понимать</h3>
      <ul>
        <li><b>Соглашение о вызовах x86-64 (System V ABI):</b> первые 6 аргументов функции передаются через регистры: <code>RDI</code>, <code>RSI</code>, <code>RDX</code>, <code>RCX</code>, <code>R8</code>, <code>R9</code>; возвращаемое значение — в <code>RAX</code>; вершина стека — <code>RSP</code>; текущая инструкция — <code>RIP</code>.</li>
        <li><b>Указатели и массивы:</b> <code>&amp;x</code> — адрес переменной <code>x</code>; <code>*p</code> — значение по адресу <code>p</code>. Выражение <code>buf[i]</code> эквивалентно <code>*(buf + i)</code>. В Ghidra локальные переменные на стеке имеют имена вроде <code>local_48</code> (смещение <code>0x48</code> байт от базового указателя стека).</li>
        <li><b>Little-Endian:</b> на x86/x64 числа хранятся младшим байтом вперёд! Например, <code>0x41424344</code> в памяти лежит как <code>44 43 42 41</code> (строка <code>"DCBA"</code>).</li>
      </ul>

      <h3>Классические Pwn-уязвимости</h3>
      <pre><code>// 1. Stack Buffer Overflow (нет проверки длины)
char buf[64];
gets(buf);              // или strcpy(buf, input) -> перезаписывает сохранённый RIP!

// 2. Format String (утечка и запись в память)
printf(user_input);     // если передать "%p.%p.%p.%s" -> читаем стек и память!
                        // правильно всегда писать: printf("%s", user_input);</code></pre>
      <ul>
        <li><b>Защиты (<code>checksec</code>):</b> <code>NX</code> (стек не исполняется — нужен ROP вместо шеллкода), <code>Canary</code> (случайное слово перед адресом возврата — нужно сначала слить канарейку), <code>PIE</code> (случайный базовый адрес кода), <code>RELRO</code> (защита таблицы GOT от перезаписи).</li>
      </ul>
    </div>

    <!-- TAB 7: PYTHON 3 -->
    <div id="tab-langs" class="tab-pane" style="display:none;">
      <h2>7. Python 3 — подробный мануал для ВсОШ ИБ</h2>
      <p>На Python 3 решается большинство задач по криптографии, форензике, автоматизации веба и парсингу бинарных форматов.</p>

      <h3>1. Байты, кодировки, <code>struct</code></h3>
      <pre><code># Строки ↔ байты ↔ hex
b = "привет".encode("cp1251")     # или "utf-8"
s = b.decode("cp1251")
h = b.hex()                       # "eff0e8e2e5f2"
raw = bytes.fromhex(h)

# struct: &lt; little-endian, &gt; big-endian (сеть)
# B=1b uint, H=2b uint, I=4b uint, Q=8b uint, 8s=8 байт строка
import struct
magic, ver_maj, ver_min, pages, csum = struct.unpack("&lt;4sBBHH", raw[:10])
packed = struct.pack("&lt;I", 0xdeadbeef)</code></pre>

      <h3>2. Base64 / Base32 / Base16 и многослойное декодирование</h3>
      <pre><code>import base64
b64 = base64.b64encode(b"Cipher").decode()        # "Q2lwaGVy"
orig = base64.b64decode("Rm9ybWF0").decode()      # "Format"
b32 = base64.b32decode(b"...")
b16 = base64.b16decode(b"4732...")                # то же, что bytes.fromhex(...)</code></pre>

      <h3>3. XOR, перебор ключа, частотный анализ и логи (<code>Counter</code>)</h3>
      <pre><code>from collections import Counter

# Повторяющийся XOR
def xor_bytes(data: bytes, key: bytes) -&gt; bytes:
    return bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))

# Перебор 1-байтового XOR по известному префиксу "vsosh{"
ct = bytes.fromhex("200519051e0d...")
for k in range(256):
    pt = xor_bytes(ct, bytes([k]))
    if b"vsosh{" in pt:
        print(hex(k), pt)

# Анализ JSON-логов (как "Пульс дневника")
import json
logs = [json.loads(line) for line in open("service.log", encoding="utf-8")]
print(Counter(e.get("ip") for e in logs if e.get("status") == 500).most_common(5))</code></pre>

      <h3>4. Криптография: RSA, <code>pow</code>, корень без overflow, AES (<code>pycryptodome</code>)</h3>
      <pre><code>from Crypto.Util.number import bytes_to_long, long_to_bytes, inverse
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# Целочисленный кубический корень для RSA (e=3, m^3 &lt; n)
def icbrt(c: int) -&gt; int:
    lo, hi = 0, c
    while lo &lt; hi:
        mid = (lo + hi + 1) // 2
        if mid**3 &lt;= c: lo = mid
        else: hi = mid - 1
    return lo

m = icbrt(c)
print(long_to_bytes(m))

# Расшифрование RSA при известных p, q, e, c
phi = (p - 1) * (q - 1)
d = inverse(e, phi)
plain = long_to_bytes(pow(c, d, p * q))

# AES-CBC
pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)</code></pre>

      <h3>5. Веб (<code>requests</code>) и Pwn (<code>pwntools</code>)</h3>
      <pre><code>import requests
s = requests.Session()
r = s.post("http://localhost:8080/lab/picky/",
           headers={"User-Agent": "OlympBrowser/1.0", "X-Get-Flag": "true"},
           cookies={"role": "admin"},
           allow_redirects=False)
print(r.status_code, r.text)

from pwn import *
p = remote("127.0.0.1", 1337)     # или process("./vuln")
p.recvuntil(b"name: ")
p.sendline(b"A" * 72 + p64(0x401196))
p.interactive()</code></pre>
    </div>

    <!-- TAB 8: FIND, GREP, CURL -->
    <div id="tab-cli" class="tab-pane" style="display:none;">
      <h2>8. Linux CLI: <code>find</code>, <code>grep</code>, <code>curl</code> — подробный мануал</h2>

      <h3><code>find</code> — поиск файлов и прав доступа</h3>
      <table>
        <tr><th>Флаг / Пример</th><th>Что делает</th></tr>
        <tr><td><code>find / -name "flag.txt" 2&gt;/dev/null</code></td><td>Точный поиск по имени; <code>2&gt;/dev/null</code> скрывает ошибки <i>Permission denied</i>.</td></tr>
        <tr><td><code>find / -iname "*flag*" 2&gt;/dev/null</code></td><td>Поиск без учёта регистра с подстановкой <code>*</code>.</td></tr>
        <tr><td><code>find / -perm -4000 -type f 2&gt;/dev/null</code></td><td>Знак <code>-</code> перед маской: найти файлы, где <b>включён</b> SUID (даже если есть другие биты).</td></tr>
        <tr><td><code>find / -perm 6711 2&gt;/dev/null</code></td><td>Без <code>-</code>: найти файлы с <b>точной</b> маской <code>6711</code> (setuid+setgid+711).</td></tr>
        <tr><td><code>find / -writable -type d 2&gt;/dev/null</code></td><td>Директории, куда текущий пользователь может писать.</td></tr>
        <tr><td><code>find / -user www-data -type f 2&gt;/dev/null</code></td><td>Файлы, принадлежащие конкретному пользователю.</td></tr>
        <tr><td><code>find /var/www -mtime -1 -type f 2&gt;/dev/null</code></td><td>Файлы, изменённые за последние 24 часа (поиск веб-шеллов).</td></tr>
        <tr><td><code>find . -name "*.log" -exec grep -H "ERROR" {} \;</code></td><td>Запустить <code>grep</code> по каждому найденному файлу (<code>-H</code> печатает имя файла).</td></tr>
      </table>

      <h3><code>grep</code> — фильтрация текста и логов</h3>
      <table>
        <tr><th>Флаг / Пример</th><th>Что делает</th></tr>
        <tr><td><code>grep -rin "vsosh{" /var/www/</code></td><td><code>-r</code> рекурсивно, <code>-i</code> без учёта регистра, <code>-n</code> с номером строки.</td></tr>
        <tr><td><code>grep -rn "password" . --include="*.py"</code></td><td>Искать только в файлах с расширением <code>.py</code>.</td></tr>
        <tr><td><code>grep -v "200" access.log</code></td><td><code>-v</code> инверсия: показать все строки, где <b>нет</b> подстроки <code>200</code>.</td></tr>
        <tr><td><code>grep -C 3 "ERROR" service.log</code></td><td>Контекст: 3 строки до и 3 после совпадения (<code>-B</code> до, <code>-A</code> после).</td></tr>
        <tr><td><code>grep -E "198\.51\.100\.[0-9]+" log</code></td><td><code>-E</code> расширенные регулярные выражения (egrep).</td></tr>
        <tr><td><code>grep -c '"level": "ERROR"' service.log</code></td><td><code>-c</code> сразу посчитать количество совпавших строк.</td></tr>
        <tr><td><code>strings binary | grep -i "flag"</code></td><td>Вытащить читаемые строки из бинарника и отфильтровать по слову <code>flag</code>.</td></tr>
      </table>

      <h3><code>curl</code> — работа с HTTP/API из консоли</h3>
      <table>
        <tr><th>Флаг / Пример</th><th>Что делает</th></tr>
        <tr><td><code>curl -i http://url/</code></td><td>Показать HTTP-статус, заголовки ответа и тело (<code>-I</code> — только заголовки, HEAD).</td></tr>
        <tr><td><code>curl -v https://example.com</code></td><td>Подробный отладочный вывод: IP, TLS, отправленные (<code>&gt;</code>) и полученные (<code>&lt;</code>) заголовки.</td></tr>
        <tr><td><code>curl -L http://url/redir</code></td><td>Следовать по редиректам (<code>301/302</code>).</td></tr>
        <tr><td><code>curl -X POST -d "u=admin&amp;p=123" http://url/login</code></td><td>Задать HTTP-метод (<code>-X</code>) и тело формы (<code>-d</code>).</td></tr>
        <tr><td><code>curl --json '{"id":1}' http://url/api</code></td><td>Отправить JSON с правильным <code>Content-Type: application/json</code>.</td></tr>
        <tr><td><code>curl -A "MyAgent" -b "role=admin" -H "X-Get-Flag: true" http://url/</code></td><td>Подменить <code>User-Agent</code> (<code>-A</code>), <code>Cookie</code> (<code>-b</code>) и добавить любой заголовок (<code>-H</code>).</td></tr>
        <tr><td><code>curl -s -o /dev/null -w "%{http_code}\n" http://url/admin</code></td><td>Тихий режим (<code>-s</code>), вывести только HTTP-код ответа (удобно для перебора путей в цикле).</td></tr>
      </table>

      <h3>Фрагменты man / --help с пояснением</h3>
      <div class="out"><code>$ man find | sed -n '1,10p'
FIND(1)                     General Commands Manual                    FIND(1)

NAME
       find - search for files in a directory hierarchy

SYNOPSIS
       find [-H] [-L] [-P] [-D debugopts] [-Olevel]
            [starting-point...] [expression]

$ find --help | head -n 2
Usage: find [-H] [-L] [-P] [-Olevel] [-D debugopts] [path...] [expression]</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>NAME</code> — назначение; <code>SYNOPSIS</code> — общий синтаксис,
        квадратные скобки — необязательные части. Дальше в man идут DESCRIPTION, OPTIONS, EXAMPLES.
        Навигация: <code>man find</code>, затем <code>/perm</code> (поиск) и <code>n</code> (следующее).
        <code>--help</code> даёт краткую версию, <code>man</code> — полную.
      </div>
      <div class="out"><code>$ grep --help | head -n 4
Usage: grep [OPTION]... PATTERNS [FILE]...
Search for PATTERNS in each FILE.

$ curl --help all | grep -E " -i,| -b,| -H,| -A,"
 -A, --user-agent &lt;name&gt;  Send User-Agent &lt;name&gt; to server
 -b, --cookie &lt;data|filename&gt;  Send cookies from string/file
 -H, --header &lt;header/@file&gt;  Pass custom header(s) to server
 -i, --include  Include protocol response headers in the output</code></div>

      <h3>Боевые конвейеры (Pipelines)</h3>
      <pre><code># Топ-5 IP-адресов по числу ошибок 500 в JSON-логе (через jq)
grep '"status": 500' service.log | jq -r '.ip' | sort | uniq -c | sort -nr | head -n 5

# Перебор скрытых директорий через curl
for w in admin secret backup api console; do
  echo -n "$w: "; curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8080/lab/debug/$w
done</code></pre>
    </div>

    <!-- TAB 9: POWERSHELL -->
    <div id="tab-pwsh" class="tab-pane" style="display:none;">
      <h2>9. PowerShell (<code>pwsh</code>) — подробный мануал</h2>
      <p>Главное отличие PowerShell от Bash: по конвейеру (<code>|</code>) передаются не сырые строки, а <b>объекты со свойствами</b> (<code>.StatusCode</code>, <code>.Message</code>, <code>.Length</code>), поэтому их удобно фильтровать и сортировать без <code>awk</code>.</p>

      <h3>Чтение и поиск (<code>Get-Content</code>, <code>Select-String</code>)</h3>
      <pre><code># Чтение файлов (алиасы: gc, cat)
Get-Content -Path "service.log" -Tail 50           # последние 50 строк
Get-Content -Path "service.log" -TotalCount 20     # первые 20 строк
Get-Content -Path "service.log" -Wait              # мониторинг в реальном времени
$raw = Get-Content -Path "dump.txt" -Raw           # прочитать весь файл одной строкой

# Поиск по шаблону (аналог grep, алиас: sls)
Select-String -Path "auth.log" -Pattern "Failed|Unauthorized"
Select-String -Path "syslog.txt" -Pattern "ERROR" -Context 2, 5   # 2 строки до, 5 после
Get-ChildItem -Recurse -Filter "*.py" | Select-String -Pattern "flag|SECRET"</code></pre>

      <h3>Разбор JSON-логов и фильтрация объектов</h3>
      <pre><code># Превратить строки JSON-лога в объекты PowerShell и сгруппировать 500-е ошибки по path
Get-Content "service.log" | ForEach-Object { $_ | ConvertFrom-Json } |
  Where-Object { $_.status -eq 500 } |
  Group-Object path | Sort-Object Count -Descending | Select-Object Count, Name</code></pre>

      <h3>Анализ журналов Windows (<code>Get-WinEvent</code>)</h3>
      <p>Ключевые Event ID на задачах по форензике Windows:</p>
      <ul>
        <li><code>4624</code> / <code>4625</code> — успешный / неудачный вход в систему (Security log).</li>
        <li><code>4688</code> — создание нового процесса (запуск программы).</li>
        <li><code>4104</code> — выполнение блока скрипта PowerShell (Script Block Logging).</li>
        <li><code>1102</code> — очистка журнала аудита (след заметания следов).</li>
      </ul>
      <pre><code># Поиск обфусцированных скриптов в живом журнале или оффлайн .evtx файле
Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-PowerShell/Operational'; ID=4104} |
  Where-Object { $_.Message -match "FromBase64String|iex|DownloadString" } |
  Select-Object TimeCreated, Message

Get-WinEvent -Path "C:\Cases\Security.evtx" | Where-Object { $_.Id -eq 4625 } | Select-Object -First 20</code></pre>

      <h3>Веб-запросы и декодирование в PowerShell</h3>
      <pre><code># HTTP-запрос с заголовками и проверкой ответа
$r = Invoke-WebRequest -Uri "http://localhost:8080/lab/xff-idor/factory/gifts" `
     -Headers @{"X-Forwarded-For"="127.0.0.1"} -UseBasicParsing
$r.StatusCode; $r.Headers; $r.Content

# Декодирование Base64 и подсчёт SHA256-хэша файла
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("dnNvc2h7dGVzdH0="))
Get-FileHash -Path "suspicious.exe" -Algorithm SHA256</code></pre>

      <h3>Пример вывода: группировка ошибок из JSON-лога</h3>
      <div class="out"><code>PS&gt; Get-Content service.log | ConvertFrom-Json |
&gt;&gt;   Where-Object { $_.status -eq 500 } |
&gt;&gt;   Group-Object path | Sort-Object Count -Descending |
&gt;&gt;   Select-Object Count, Name

Count Name
----- ----
   12 /api/login
    3 /api/orders</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> <code>ConvertFrom-Json</code> превращает строки в объекты, затем
        <code>Where-Object</code> оставляет статус 500, <code>Group-Object path</code> считает
        повторы, <code>Sort-Object -Descending</code> сортирует по убыванию. Чаще всего падает
        <code>/api/login</code> — его и проверяем в первую очередь.
      </div>
    </div>

    <!-- TAB 10: ALL TOOLS -->
    <div id="tab-tools" class="tab-pane" style="display:none;">
      <h2>10. Программы и утилиты — справочник по категориям</h2>

      <h3>Фрагменты --help / -h утилит</h3>
      <div class="out"><code>$ nmap --help | head -n 3
Nmap 7.94SVN ( https://nmap.org )
Usage: nmap [Scan Type(s)] [Options] {target specification}

$ tcpdump -h 2&gt;&amp;1 | head -n 3
tcpdump version 4.99.4
Usage: tcpdump [-aAbdDefhHIJKlLnNOpqStuUvxX#] [ -B size ] ...

$ binwalk -h | head -n 4
Binwalk v2.3.4
Usage: binwalk [OPTIONS] [FILE1] [FILE2] [FILE3] ...</code></div>
      <div class="cheat-box">
        <b>Разбор:</b> строка <code>Usage:</code> показывает синтаксис и доступные опции.
        <code>nmap</code> — сканер портов/сервисов, <code>tcpdump</code> — сниффер и чтение pcap,
        <code>binwalk</code> — поиск и извлечение встроенных файлов. <code>2&gt;&amp;1</code>
        перенаправляет stderr в stdout, чтобы работал <code>head</code>.
      </div>

      <h3>Сети и трафик</h3>
      <ul>
        <li><b>Wireshark</b> — графический анализатор <code>.pcap/.pcapng</code>. Полезно: <i>Follow TCP Stream</i>, <i>Export Objects</i>, фильтр по IP/порту/протоколу.</li>
        <li><b>tcpdump</b> — консольный сниффер: <code>tcpdump -r file.pcap -nn -A</code> (быстро посмотреть ASCII-данные в пакетах).</li>
        <li><b>Nmap</b> — сканер портов и сервисов: <code>nmap -sV -sC -p- target</code>.</li>
        <li><b>Netcat (<code>nc</code>) / Socat</b> — подключение к сырым TCP/UDP-сервисам (для интерактива с Pwn/Crypto стендами: <code>nc host port</code>).</li>
      </ul>

      <h3>Веб-безопасность</h3>
      <ul>
        <li><b>Burp Suite Community</b> — локальный HTTP-прокси (<code>127.0.0.1:8080</code>), вкладки <i>Proxy → Intercept</i> (перехват и правка запроса на лету) и <i>Repeater</i> (многократная отправка с правками).</li>
        <li><b>DevTools браузера (F12)</b> — вкладки <i>Network</i> (заголовки, редиректы), <i>Application</i> (Cookies, localStorage), <i>Sources/Console</i> (клиентский JS).</li>
        <li><b>sqlmap</b> — автоматический поиск и раскрутка SQL-инъекций (<code>sqlmap -u "http://site/?id=1" --dbs</code>).</li>
      </ul>

      <h3>Криптография, стеганография и форензика</h3>
      <ul>
        <li><b>CyberChef</b> — веб-инструмент (есть и оффлайн-версия): цепочки рецептов Base64/32/16, XOR, ROT, AES, Magic (автоопределение кодировки).</li>
        <li><b>OpenSSL</b> — работа с ключами/сертификатами: <code>openssl x509 -in cert.pem -text -noout</code>, расшифровка RSA/AES.</li>
        <li><b>Binwalk</b> — поиск и извлечение вшитых файлов/архивов из картинок и прошивок: <code>binwalk -e file.png</code>.</li>
        <li><b>ExifTool</b> — чтение метаданных (автор, GPS, комментарии) из картинок/PDF: <code>exiftool image.jpg</code>.</li>
        <li><b>zsteg / Steghide / Stegsolve</b> — поиск LSB-стеганографии в PNG/BMP (<code>zsteg img.png</code>) и извлечение скрытых данных в JPEG (<code>steghide extract -sf img.jpg</code>).</li>
        <li><b>Volatility 3</b> — анализ дампов оперативной памяти RAM (<code>vol -f mem.raw windows.pslist</code>).</li>
        <li><b>Autopsy / Sleuth Kit</b> — разбор образов дисков, восстановление удалённых файлов.</li>
      </ul>

      <h3>Реверс-инжиниринг и Pwn</h3>
      <ul>
        <li><b>Ghidra / IDA Free / Cutter (Rizin)</b> — дизассемблирование и декомпиляция нативных бинарников (ELF, PE).</li>
        <li><b>Jadx</b> — декомпиляция Android <code>.apk</code> в читаемый Java-код.</li>
        <li><b>dnSpy / ILSpy</b> — декомпиляция приложений под <code>.NET</code> (C#).</li>
        <li><b>uncompyle6 / pycdc</b> — декомпиляция скомпилированного Python-байткода (<code>.pyc</code>).</li>
        <li><b>GDB + pwndbg / gef</b> — динамическая отладка в Linux (брейкпоинты <code>b main</code>, просмотр стека/регистров, поиск смещения до RIP).</li>
        <li><b>checksec / ROPgadget / one_gadget</b> — проверка защит бинарника и поиск гаджетов для ROP-цепочек.</li>
      </ul>
    </div>

    <!-- TAB 11: FORMAT 2025/26 -->
    <div id="tab-format" class="tab-pane" style="display:none;">
      <h2>11. Формат муниципального этапа 2025/26 (профиль «ИБ»)</h2>
      <p>Материалы: ВсОШ, предмет «Информатика», профиль «Информационная безопасность» и олимпиада Сириуса. Тур делится на теоретическую и практическую части.</p>

      <h3>Теория: проектный тур (Red Team / Blue Team)</h3>
      <ul>
        <li>Выбирается <b>одно направление</b> и даются ответы на 5 вопросов, каждый <b>до 150 слов</b> (лишнее не учитывается).</li>
        <li><b>Blue Team</b> — разработка защитного решения: проблема ИБ, цель/задачи, требования, алгоритм, преимущества перед аналогами.</li>
        <li><b>Red Team</b> — исследование уязвимостей: класс уязвимости и актуальность, концепция инструмента, автоматизация/воспроизводимость, алгоритм, результаты и рекомендации по устранению.</li>
        <li>Ключевое: указать тактики <b>MITRE ATT&amp;CK</b>, измеримые требования и сравнение с существующими решениями. Проект под ст. 273 УК РФ (вредоносное ПО) — 0 баллов.</li>
      </ul>

      <h3>Практика: CTF-задания (10–11 класс)</h3>
      <table>
        <tr><th>Категория</th><th>Задание прошлого года</th><th>Что тренировать</th></tr>
        <tr><td>crypto</td><td>«Сломанная гирлянда» — расшифровать флаг по <code>task.py</code></td><td>RSA (малый e, факторизация), XOR, Base, гаммирование</td></tr>
        <tr><td>misc</td><td>«Новогодний инцидент» — найти 7 объектов по маскам прав</td><td><code>find / -perm</code>, SUID/SGID/sticky, <code>submit &lt;путь&gt;</code></td></tr>
        <tr><td>web</td><td>«Фабрика подарков» (X-Forwarded-For), «ИкраМаркет» (IDOR)</td><td>обход проверки IP, IDOR, SQLi, SSTI</td></tr>
        <tr><td>reverse</td><td>«Комната с подарками» — проверка пароля в бинарнике</td><td>Ghidra, строки, декомпиляция, patch</td></tr>
        <tr><td>forensics</td><td>«Катастрофа на фабрике» (1/4–4/4): SUID, ключ, техника</td><td>анализ логов, SUID/privesc, MITRE, поиск ключей</td></tr>
        <tr><td>szi</td><td>«Атака Гринча» — <code>iptables</code> по строке</td><td>цепочки INPUT/OUTPUT, <code>-m string</code>, DROP/REJECT</td></tr>
      </table>

      <div class="cheat-box">
        <b>Как готовиться в тренажёре:</b> пройдите тесты по нужной теме (<code>/quiz?topic=...</code>),
        разберите конспекты выше, затем отработайте практический стенд соответствующей категории
        (<code>/lab/...</code> или SSH). Ограничение попыток в реальных заданиях — 1–3, поэтому
        сначала проверяйте гипотезу локально.
      </div>
    </div>

    <!-- TAB 12: TASK BREAKDOWN -->
    <div id="tab-tasks" class="tab-pane" style="display:none;">
      <h2>Разбор всех заданий</h2>
      <!--TASKS_PLACEHOLDER-->
    </div>
  </section>
</main>

<script>
function currentTabFromHash() {
  var id = (location.hash || '').replace('#', '');
  return document.getElementById('tab-' + id) ? id : 'home';
}
function showTab(id, el, push) {
  if (!document.getElementById('tab-' + id)) id = 'home';
  document.querySelectorAll('.tab-pane').forEach(function (p) { p.style.display = 'none'; });
  document.getElementById('tab-' + id).style.display = 'block';
  document.querySelectorAll('.side-link').forEach(function (l) { l.classList.remove('active'); });
  if (el) el.classList.add('active');
  var bb = document.getElementById('backBtn');
  if (bb) bb.style.display = (id === 'home') ? 'none' : 'inline-flex';
  if (push !== false) {
    var target = (id === 'home') ? location.pathname : '#' + id;
    var current = location.hash || '';
    if (current !== (id === 'home' ? '' : '#' + id)) {
      history.pushState({ tab: id }, '', target);
    }
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function goTab(id) { showTab(id, null, true); }
function copyTabLink() {
  var url = location.origin + location.pathname + location.hash;
  var b = document.getElementById('linkBtn');
  var done = function () {
    if (!b) return;
    b.textContent = 'Скопировано';
    setTimeout(function () { b.textContent = 'Скопировать ссылку'; }, 1200);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(url).then(done, done);
  } else {
    done();
  }
}
window.addEventListener('popstate', function () { showTab(currentTabFromHash(), null, false); });
window.addEventListener('hashchange', function () { showTab(currentTabFromHash(), null, false); });
showTab(currentTabFromHash(), null, false);
</script>
</body>
</html>
"""
    return (
        html.replace("<!--TASKS_PLACEHOLDER-->", _render_task_breakdown(questions, labs))
        .replace("{{QCOUNT}}", str(len(questions)))
        .replace("{{LABCOUNT}}", str(len(labs)))
    )
