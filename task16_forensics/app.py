import json
from flask import Flask, request, render_template_string, Response

app = Flask(__name__)

# Mini JSON log similar to "Пульс дневника"
LOG_LINES = [
    {"ts": "2026-11-01T10:00:01", "level": "INFO", "ip": "10.0.0.5", "path": "/index", "status": 200, "ua": "Mozilla/5.0 Chrome/126"},
    {"ts": "2026-11-01T10:01:12", "level": "INFO", "ip": "10.0.0.8", "path": "/api/news", "status": 200, "ua": "Mozilla/5.0 Firefox/128"},
    {"ts": "2026-11-01T10:02:00", "level": "WARN", "ip": "198.51.100.42", "path": "/api/export", "query": {"file": "../../etc/passwd"}, "status": 403, "ua": "curl/8.4.0"},
    {"ts": "2026-11-01T10:02:05", "level": "ERROR", "ip": "198.51.100.42", "path": "/api/export", "query": {"file": "/flag.txt"}, "status": 500, "ua": "curl/8.4.0"},
    {"ts": "2026-11-01T10:02:10", "level": "ERROR", "ip": "198.51.100.42", "path": "/api/export", "query": {"file": "../app.py"}, "status": 500, "ua": "curl/8.4.0"},
    {"ts": "2026-11-01T10:03:00", "level": "INFO", "ip": "10.0.0.9", "path": "/robots.txt", "status": 200, "ua": "Googlebot/2.1"},
]
LOG_TEXT = "\n".join(json.dumps(x, ensure_ascii=False) for x in LOG_LINES)

# Mini hex dump with hidden ASCII secret between two records
DUMP_HEX = (
    b"HDR1\x01\x00" + b"PAGE1:hello_world___" + b"HIDDEN:vsosh{hex_gap_found}" + b"PAGE2:end_of_file___"
).hex()

HTML = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 16: Forensics Practice</title></head>
<body style="font-family:sans-serif; max-width:820px; margin:2rem auto; line-height:1.5;">
  <h2>Практика по форензике (логи + hex-дамп)</h2>

  <h3>1. Анализ JSON-логов (<a href="access.log">скачать access.log</a>)</h3>
  <form method="post">
    <input type="hidden" name="task" value="1">
    IP атакующего: <input name="ip" placeholder="192.0.2.1"><br><br>
    Кол-во записей ERROR: <input name="err" placeholder="0"><br><br>
    Тип атаки (Path Traversal / XSS / Brute): <input name="atk" placeholder="..."><br><br>
    <button type="submit">Проверить 1</button>
    {% if msg1 %}<p><b>{{ msg1 }}</b></p>{% endif %}
  </form>

  <hr>
  <h3>2. Поиск скрытых байтов в hex-дампе</h3>
  <p><code>{{ dump_hex }}</code></p>
  <form method="post">
    <input type="hidden" name="task" value="2">
    Флаг из дампа: <input name="flag" placeholder="vsosh{...}" style="width:280px;">
    <button type="submit">Проверить 2</button>
    {% if msg2 %}<span><b>{{ msg2 }}</b></span>{% endif %}
  </form>
</body>
</html>"""

@app.route("/access.log")
def get_log():
    return Response(LOG_TEXT, mimetype="text/plain")

@app.route("/", methods=["GET", "POST"])
def index():
    msg1 = ""
    msg2 = ""
    if request.method == "POST":
        t = request.form.get("task")
        if t == "1":
            ip = request.form.get("ip", "").strip()
            err = request.form.get("err", "").strip()
            atk = request.form.get("atk", "").strip().lower()
            if ip == "198.51.100.42" and err == "2" and "traversal" in atk:
                msg1 = "Верно! Флаг: vsosh{log_forensics_ok}"
            else:
                msg1 = "Есть ошибка — проверь IP, число ERROR и параметр file."
        elif t == "2":
            if request.form.get("flag", "").strip() == "vsosh{hex_gap_found}":
                msg2 = "Верно!"
            else:
                msg2 = "Неверно."
    return render_template_string(HTML, dump_hex=DUMP_HEX, msg1=msg1, msg2=msg2)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
