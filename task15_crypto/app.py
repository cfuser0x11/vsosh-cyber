from flask import Flask, request, render_template_string

app = Flask(__name__)

# Precomputed RSA e=3 (m^3 < n) for "vsosh{small_e_rsa}"
M_BYTES = b"vsosh{small_e_rsa}"
M_INT = int.from_bytes(M_BYTES, "big")
C_RSA = M_INT ** 3
N_RSA = 10**180 + 7  # large dummy modulus > C_RSA

# XOR single-byte key 0x5A on b"vsosh{xor_1s_easy}"
XOR_HEX = bytes(b ^ 0x5A for b in b"vsosh{xor_1s_easy}").hex()

# Layered: b"vsosh{l4y3rs_op}" -> b64 -> b32 -> hex
import base64
LAYER_HEX = base64.b16encode(base64.b32encode(base64.b64encode(b"vsosh{l4y3rs_op}"))).decode()

HTML = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 15: Crypto Practice</title></head>
<body style="font-family:sans-serif; max-width:820px; margin:2rem auto; line-height:1.5;">
  <h2>Практика по криптографии (формат ВсОШ)</h2>

  <h3>1. Малая экспонента RSA (e = 3, без padding)</h3>
  <p><code>e = 3</code><br><code>c = {{ c_rsa }}</code></p>
  <form method="post">
    <input type="hidden" name="task" value="1">
    <input name="flag" placeholder="vsosh{...}" style="width:280px;">
    <button type="submit">Проверить 1</button>
    {% if msg1 %}<span><b>{{ msg1 }}</b></span>{% endif %}
  </form>

  <hr>
  <h3>2. Однобайтовый XOR</h3>
  <p>Hex шифртекста (ключ 1 байт, начинается с <code>vsosh{</code>):<br><code>{{ xor_hex }}</code></p>
  <form method="post">
    <input type="hidden" name="task" value="2">
    <input name="flag" placeholder="vsosh{...}" style="width:280px;">
    <button type="submit">Проверить 2</button>
    {% if msg2 %}<span><b>{{ msg2 }}</b></span>{% endif %}
  </form>

  <hr>
  <h3>3. Матрёшка кодировок</h3>
  <p>Размотайте цепочку (Hex / Base32 / Base64):<br><code style="word-break:break-all;">{{ layer_hex }}</code></p>
  <form method="post">
    <input type="hidden" name="task" value="3">
    <input name="flag" placeholder="vsosh{...}" style="width:280px;">
    <button type="submit">Проверить 3</button>
    {% if msg3 %}<span><b>{{ msg3 }}</b></span>{% endif %}
  </form>
</body>
</html>"""

@app.route("/", methods=["GET", "POST"])
def index():
    msgs = {"1": "", "2": "", "3": ""}
    if request.method == "POST":
        t = request.form.get("task", "")
        fl = request.form.get("flag", "").strip()
        expected = {"1": "vsosh{small_e_rsa}", "2": "vsosh{xor_1s_easy}", "3": "vsosh{l4y3rs_op}"}
        if t in expected:
            msgs[t] = "Верно!" if fl == expected[t] else "Неверно, попробуй ещё."
    return render_template_string(
        HTML,
        c_rsa=C_RSA,
        xor_hex=XOR_HEX,
        layer_hex=LAYER_HEX,
        msg1=msgs["1"],
        msg2=msgs["2"],
        msg3=msgs["3"],
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
