from flask import Flask, request, render_template_string

app = Flask(__name__)
app.config["SECRET_FLAG"] = "vsosh{practice_ssti_jinja2_pwned}"

@app.route("/")
def index():
    tpl = request.args.get("tpl", "Добро пожаловать на доску объявлений!")
    # Intentionally vulnerable to SSTI for educational practice
    rendered = render_template_string(tpl)
    return f"""<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 14: SSTI Practice</title></head>
<body style="font-family:sans-serif; max-width:720px; margin:2rem auto;">
  <h2>Тренажёр: Серверная шаблонная инъекция (SSTI)</h2>
  <p>По мотивам «Пульс дневника» (ВсОШ 2026–27). Передайте шаблон в параметр <code>?tpl=</code>.</p>
  <form method="get" action=".">
    <input name="tpl" value="" placeholder="Например: {{7*7}}" style="width:320px; padding:6px;">
    <button type="submit">Отправить</button>
  </form>
  <div style="margin-top:1rem; padding:1rem; background:#f3f4f6; border-radius:8px;">
    <b>Результат:</b><br>{rendered}
  </div>
  <p style="color:#666; font-size:0.9rem;">Цель: достаньте значение <code>SECRET_FLAG</code> из конфигурации Flask (<code>config</code>).</p>
</body>
</html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
