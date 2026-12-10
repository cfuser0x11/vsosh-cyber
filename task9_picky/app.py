from flask import Flask, request, make_response

app = Flask(__name__)

@app.route("/", methods=["GET", "POST", "PUT", "OPTIONS"])
def index():
    if request.method != "POST":
        resp = make_response("Мне не нравится GET! Попробуй POST.\n", 405)
        resp.headers["X-Hint"] = "Use POST"
        return resp
    if request.headers.get("User-Agent", "") != "OlympBrowser/1.0":
        return "Не тот User-Agent. Я пускаю только OlympBrowser/1.0\n", 403
    if request.cookies.get("role") != "admin":
        return "Где твоя cookie role=admin?\n", 403
    if request.headers.get("X-Get-Flag") != "true":
        return "Почти! Добавь заголовок X-Get-Flag: true\n", 400
    return "Ладно, держи: vsosh{practice_curl_master}\n", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
