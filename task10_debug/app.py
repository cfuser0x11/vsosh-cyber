from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["DEBUG"] = True
app.config["CLOSED_ARCHIVE_PATH"] = "/api/v1/closed_archive_1961"

BOOKS = [
    {"id": 1, "title": "Основы криптографии", "author": "Иванов И.И."},
    {"id": 2, "title": "Компьютерные сети", "author": "Таненбаум Э."},
]

@app.route("/")
def index():
    return (
        "<h2>Электронный каталог библиотеки</h2>"
        "<ul>"
        "<li><a href='books?id=1'>Книга 1</a></li>"
        "<li><a href='books?id=2'>Книга 2</a></li>"
        "</ul>"
        "<p>Попробуйте передать некорректный параметр, чтобы увидеть отладочную информацию.</p>"
    )

@app.route("/books")
def get_book():
    # Intentionally crashes on non-int id when DEBUG=True
    book_id = int(request.args.get("id", "1"))
    for b in BOOKS:
        if b["id"] == book_id:
            return jsonify(b)
    return jsonify({"error": "Not found"}), 404

@app.route("/api/v1/closed_archive_1961")
def closed_archive():
    return jsonify({
        "section": "Закрытый фонд",
        "flag": "vsosh{practice_debug_leak_1961}",
    })

@app.errorhandler(Exception)
def debug_error(err):
    import traceback
    routes = [str(r) for r in app.url_map.iter_rules()]
    return (
        f"<h3>Debug Error: {type(err).__name__}: {err}</h3>"
        f"<pre>{traceback.format_exc()}</pre>"
        f"<h4>Registered routes:</h4><pre>{chr(10).join(routes)}</pre>",
        500,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
