from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

ORDERS = {
    101: {"user": "ivanov", "item": "Клавиатура", "note": "Обычный заказ"},
    102: {"user": "petrova", "item": "Книга по криптографии", "note": "Обычный заказ"},
    103: {"user": "admin", "item": "Секретный подарок", "note": "vsosh{practice_idor_order_103}"},
    104: {"user": "sidorov", "item": "Мышь", "note": "Обычный заказ"},
}

HOME = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 12: XFF + IDOR</title></head>
<body style="font-family:sans-serif; max-width:720px; margin:2rem auto;">
  <h2>Тренажёр: Фабрика подарков &amp; ИкраМаркет</h2>
  <p>Здесь сразу две задачи из ВсОШ 2025–26:</p>
  <ul>
    <li><b>Флаг 1 (Local Network Bypass):</b> <a href="factory/gifts">factory/gifts</a> — список подарков доступен только из локальной сети (<code>127.0.0.1</code>). Попробуйте обойти проверку заголовками.</li>
    <li><b>Флаг 2 (IDOR):</b> <a href="order?id=101">order?id=101</a> — просмотр заказа №101. Найдите заказ администратора!</li>
  </ul>
</body>
</html>"""

@app.route("/")
def index():
    return render_template_string(HOME)

@app.route("/factory/gifts")
def factory_gifts():
    xff = request.headers.get("X-Forwarded-For", "")
    xri = request.headers.get("X-Real-IP", "")
    client_ip = xff.split(",")[0].strip() if xff else (xri.strip() or request.remote_addr)
    if client_ip != "127.0.0.1":
        return (
            f"Доступ запрещён! Ваш IP ({client_ip}) не входит в локальную сеть фабрики (127.0.0.1).\n",
            403,
        )
    return jsonify({
        "status": "ok",
        "gifts": ["Умные часы", "Ноутбук", "vsosh{practice_xff_local_bypass}"],
    })

@app.route("/order")
def order():
    oid = request.args.get("id", type=int)
    if oid is None or oid not in ORDERS:
        return jsonify({"error": "Заказ не найден"}), 404
    return jsonify({"id": oid, **ORDERS[oid]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
