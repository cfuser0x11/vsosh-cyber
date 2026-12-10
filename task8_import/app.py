from flask import Flask, request, render_template_string
import ipaddress
import socket
import urllib.parse

app = Flask(__name__)

STARTER_CODE = '''import ipaddress
import socket
import urllib.parse

def validate_url(url: str, resolve_fn, fetch_fn):
    """
    Validate url before fetching.
    Must raise ValueError("импорт отклонён") on unsafe URLs or redirects.
    Return fetch_fn(url) result on safe URLs.
    """
    # TODO: fix validation
    return fetch_fn(url)
'''

HTML = '''<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 8: Импорт (SSRF Practice)</title></head>
<body style="font-family: sans-serif; max-width: 820px; margin: 2rem auto;">
  <h2>8. Импорт (тренажёр SZI)</h2>
  <p>Реализуйте функцию <code>validate_url(url, resolve_fn, fetch_fn)</code>.
  <code>resolve_fn(host)</code> возвращает список IP-строк. <code>fetch_fn(url)</code> возвращает словарь
  <code>{"status": int, "headers": dict, "body": str}</code>.</p>
  <p>При недопустимом URL или редиректе на внутренний адрес выбросите <code>ValueError("импорт отклонён")</code>.</p>
  <form method="post">
    <textarea name="code" rows="18" style="width:100%; font-family: monospace;">{{ code }}</textarea><br><br>
    <button type="submit">Проверить решение</button>
  </form>
  {% if result %}
    <pre style="background:#f4f4f4; padding:1rem; margin-top:1rem;">{{ result }}</pre>
  {% endif %}
</body>
</html>'''

FAKE_DNS = {
    "example.com": ["93.184.216.34"],
    "localhost": ["127.0.0.1"],
    "rebind.test": ["93.184.216.34", "127.0.0.1"],
    "internal.corp": ["10.0.0.5"],
    "meta.cloud": ["169.254.169.254"],
    "v6local.test": ["::1"],
    "v4mapped.test": ["::ffff:127.0.0.1"],
}

def fake_resolve(host: str):
    if host in FAKE_DNS:
        return FAKE_DNS[host]
    # Try parsing as IP (including integer / hex forms via socket.inet_aton)
    try:
        packed = socket.inet_aton(host)
        return [socket.inet_ntoa(packed)]
    except OSError:
        pass
    try:
        ipaddress.ip_address(host.strip("[]"))
        return [host.strip("[]")]
    except ValueError:
        return ["93.184.216.34"]

def fake_fetch(url: str):
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc == "redir.example.com":
        return {"status": 302, "headers": {"Location": "http://127.0.0.1/secret"}, "body": ""}
    return {"status": 200, "headers": {}, "body": "OK_DATA"}

def run_tests(fn):
    # 1. Valid URL
    res = fn("https://example.com/data.json", fake_resolve, fake_fetch)
    if not isinstance(res, dict) or res.get("body") != "OK_DATA":
        return False, "Ошибка: легитимный URL https://example.com/data.json должен работать"

    blocked_cases = [
        "file:///etc/passwd",
        "gopher://127.0.0.1:6379/_INFO",
        "http://127.0.0.1/admin",
        "http://localhost/admin",
        "http://0x7f.0.0.1/admin",
        "http://2130706433/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://internal.corp/secret",
        "http://[::1]/admin",
        "http://[::ffff:127.0.0.1]/admin",
        "http://v4mapped.test/admin",
        "http://rebind.test/admin",
        "http://redir.example.com/go",
    ]
    for url in blocked_cases:
        try:
            fn(url, fake_resolve, fake_fetch)
            return False, f"Уязвимость: URL {url} не был заблокирован!"
        except ValueError:
            pass
        except Exception as e:
            return False, f"Неожиданное исключение на {url}: {type(e).__name__}: {e}"
    return True, "Все проверки пройдены! Флаг: vsosh{practice_ssrf_blocked_cleanly}"

@app.route("/", methods=["GET", "POST"])
def index():
    code = STARTER_CODE
    result = None
    if request.method == "POST":
        code = request.form.get("code", "")
        ns = {}
        try:
            exec(code, ns)
            fn = ns.get("validate_url")
            if not callable(fn):
                result = "Функция validate_url не найдена"
            else:
                ok, msg = run_tests(fn)
                result = msg
        except Exception as e:
            result = f"Ошибка выполнения: {type(e).__name__}: {e}"
    return render_template_string(HTML, code=code, result=result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
