import subprocess

from flask import Flask, request, render_template_string

app = Flask(__name__)


@app.route("/")
def index():
    host = request.args.get("host", "127.0.0.1")
    output = ""
    if host:
        try:
            proc = subprocess.run(
                "echo Проверяю " + host,
                shell=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
            output = (proc.stdout or "") + (proc.stderr or "")
        except Exception as exc:
            output = "Ошибка: %s" % exc
    return render_template_string(TEMPLATE, host=host, output=output)


TEMPLATE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>lab cmdi</title>
<style>
body{background:#0F1115;color:#E6E8EC;font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 16px;line-height:1.5}
a{color:#947BFF}
code,pre{background:#171A21;border:1px solid #2A2F3A;border-radius:8px;color:#9CDCFE}
code{padding:2px 6px}
pre{white-space:pre-wrap;padding:14px}
input[type=text]{background:#1F232C;border:1px solid #2A2F3A;color:#E6E8EC;padding:9px 12px;border-radius:8px;width:340px}
button{background:#7C5CFF;color:#fff;border:0;padding:9px 14px;border-radius:8px;cursor:pointer}
</style></head>
<body>
<h2>19. Диагностика хоста</h2>
<p>Сервис «проверяет» указанный хост через shell.</p>
<form method="get">
  <input type="text" name="host" value="{{ host }}" placeholder="127.0.0.1">
  <button type="submit">Проверить</button>
</form>
<h3>Вывод</h3>
<pre>{{ output }}</pre>
</body></html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
