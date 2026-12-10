import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS users")
    c.execute("DROP TABLE IF EXISTS secrets")
    c.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    c.execute("CREATE TABLE secrets (id INTEGER PRIMARY KEY, flag TEXT)")
    c.execute("INSERT INTO users VALUES (1, 'guest', 'guest123', 'user')")
    c.execute("INSERT INTO users VALUES (2, 'director', 'sup3r_s3cr3t_p@ss', 'admin')")
    c.execute("INSERT INTO secrets VALUES (1, 'vsosh{practice_sqli_union_master}')")
    conn.commit()
    conn.close()

HTML = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 13: SQLi Practice</title></head>
<body style="font-family:sans-serif; max-width:720px; margin:2rem auto;">
  <h2>Учебный стенд: SQL-инъекция (прицел на регион)</h2>
  <p><b>Задача 1 (обход входа):</b> Войдите под пользователем <code>director</code>, не зная пароля.</p>
  <form method="post" action="login">
    Логин: <input name="username" value="director">
    Пароль: <input name="password" type="text">
    <button type="submit">Войти</button>
  </form>
  {% if login_msg %}<p><b>{{ login_msg }}</b></p>{% endif %}
  <hr>
  <p><b>Задача 2 (UNION SQLi):</b> Поиск пользователей по имени. Вытащите флаг из таблицы <code>secrets</code> (колонка <code>flag</code>).</p>
  <form method="get" action=".">
    Имя: <input name="q" value="{{ q }}">
    <button type="submit">Найти</button>
  </form>
  {% if rows is not none %}
    <ul>
    {% for r in rows %}
      <li>{{ r }}</li>
    {% endfor %}
    </ul>
  {% endif %}
  {% if err %}<pre style="color:crimson;">{{ err }}</pre>{% endif %}
</body>
</html>"""

@app.route("/", methods=["GET"])
def index():
    q = request.args.get("q", "")
    rows = None
    err = None
    if q:
        conn = sqlite3.connect("db.sqlite3")
        c = conn.cursor()
        sql = f"SELECT username, role FROM users WHERE username LIKE '%{q}%'"
        try:
            rows = c.execute(sql).fetchall()
        except Exception as e:
            err = f"SQLite error: {e}\nQuery: {sql}"
        conn.close()
    return render_template_string(HTML, q=q, rows=rows, err=err, login_msg=None)

@app.route("/login", methods=["POST"])
def login():
    u = request.form.get("username", "")
    p = request.form.get("password", "")
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()
    sql = f"SELECT username, role FROM users WHERE username = '{u}' AND password = '{p}'"
    try:
        row = c.execute(sql).fetchone()
        if row:
            msg = f"Успешный вход: {row[0]} (роль: {row[1]}). Флаг 1: vsosh{{practice_sqli_auth_bypass}}"
        else:
            msg = "Неверный логин или пароль."
    except Exception as e:
        msg = f"SQLite error: {e}"
    conn.close()
    return render_template_string(HTML, q="", rows=None, err=None, login_msg=msg)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)
