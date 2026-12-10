import os

from flask import Flask, request, render_template_string

app = Flask(__name__)

BASE = "/app/files"


@app.route("/")
def index():
    name = request.args.get("file", "note.txt")
    path = os.path.join(BASE, name)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as exc:
        content = "Не удалось открыть %s: %s" % (name, exc)
    return render_template_string(TEMPLATE, content=content, name=name)


TEMPLATE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>lab lfi</title>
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
<h2>18. Архив файлов</h2>
<p>Сервис отдаёт файл из каталога <code>/app/files</code> по параметру <code>file</code>.</p>
<form method="get">
  <input type="text" name="file" value="{{ name }}" placeholder="note.txt">
  <button type="submit">Показать</button>
</form>
<p>Пример: <a href="/?file=note.txt">?file=note.txt</a></p>
<h3>{{ name }}</h3>
<pre>{{ content }}</pre>
</body></html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
