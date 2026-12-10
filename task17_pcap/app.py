import struct
from flask import Flask, request, Response, render_template_string

app = Flask(__name__)

def ip_bytes(ip_str: str) -> bytes:
    return bytes(map(int, ip_str.split(".")))

def mac_bytes(mac_str: str) -> bytes:
    return bytes(int(x, 16) for x in mac_str.split(":"))

def checksum(data: bytes) -> int:
    if len(data) % 2 == 1:
        data += b"\x00"
    s = sum(struct.unpack("!%dH" % (len(data) // 2), data))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF

def make_eth(dst_mac: str, src_mac: str, ethertype: int, payload: bytes) -> bytes:
    return mac_bytes(dst_mac) + mac_bytes(src_mac) + struct.pack("!H", ethertype) + payload

def make_arp(op: int, sha: str, spa: str, tha: str, tpa: str) -> bytes:
    return struct.pack("!HHBBH", 1, 0x0800, 6, 4, op) + mac_bytes(sha) + ip_bytes(spa) + mac_bytes(tha) + ip_bytes(tpa)

def make_ipv4(proto: int, src: str, dst: str, payload: bytes, ident: int = 1) -> bytes:
    total_len = 20 + len(payload)
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, total_len, ident, 0x4000, 64, proto, 0, ip_bytes(src), ip_bytes(dst))
    cs = checksum(hdr)
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, total_len, ident, 0x4000, 64, proto, cs, ip_bytes(src), ip_bytes(dst))
    return hdr + payload

def make_tcp(src_ip: str, dst_ip: str, sport: int, dport: int, seq: int, ack: int, flags: int, payload: bytes = b"") -> bytes:
    data_offset = 5 << 4
    hdr = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, data_offset, flags, 65535, 0, 0)
    pseudo = ip_bytes(src_ip) + ip_bytes(dst_ip) + struct.pack("!BBH", 0, 6, len(hdr) + len(payload))
    cs = checksum(pseudo + hdr + payload)
    hdr = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, data_offset, flags, 65535, cs, 0)
    return hdr + payload

def make_udp(src_ip: str, dst_ip: str, sport: int, dport: int, payload: bytes) -> bytes:
    length = 8 + len(payload)
    hdr = struct.pack("!HHHH", sport, dport, length, 0)
    pseudo = ip_bytes(src_ip) + ip_bytes(dst_ip) + struct.pack("!BBH", 0, 17, length)
    cs = checksum(pseudo + hdr + payload)
    hdr = struct.pack("!HHHH", sport, dport, length, cs)
    return hdr + payload

def dns_name(name: str) -> bytes:
    out = b""
    for part in name.split("."):
        b = part.encode()
        out += bytes([len(b)]) + b
    return out + b"\x00"

def build_pcap() -> bytes:
    CLIENT_IP = "192.168.10.50"
    CLIENT_MAC = "aa:bb:cc:11:22:33"
    GW_IP = "192.168.10.1"
    GW_MAC = "de:ad:be:ef:00:01"
    FTP_IP = "203.0.113.21"
    DNS_IP = "8.8.8.8"
    WEB_IP = "198.51.100.80"

    pkts = []
    # Pkt 1: ARP Request for GW
    pkts.append(make_eth("ff:ff:ff:ff:ff:ff", CLIENT_MAC, 0x0806, make_arp(1, CLIENT_MAC, CLIENT_IP, "00:00:00:00:00:00", GW_IP)))
    # Pkt 2: ARP Reply from GW
    pkts.append(make_eth(CLIENT_MAC, GW_MAC, 0x0806, make_arp(2, GW_MAC, GW_IP, CLIENT_MAC, CLIENT_IP)))

    # Pkt 3: DNS Query for secret.olymp.local
    qname = dns_name("secret.olymp.local")
    dns_q = struct.pack("!HHHHHH", 0x1337, 0x0100, 1, 0, 0, 0) + qname + struct.pack("!HH", 1, 1)
    pkts.append(make_eth(GW_MAC, CLIENT_MAC, 0x0800, make_ipv4(17, CLIENT_IP, DNS_IP, make_udp(CLIENT_IP, DNS_IP, 54321, 53, dns_q), 10)))

    # Pkt 4: DNS Response -> 198.51.100.80
    dns_a = struct.pack("!HHHHHH", 0x1337, 0x8180, 1, 1, 0, 0) + qname + struct.pack("!HH", 1, 1)
    dns_a += struct.pack("!HHHIH", 0xC00C, 1, 1, 300, 4) + ip_bytes(WEB_IP)
    pkts.append(make_eth(CLIENT_MAC, GW_MAC, 0x0800, make_ipv4(17, DNS_IP, CLIENT_IP, make_udp(DNS_IP, CLIENT_IP, 53, 54321, dns_a), 11)))

    # Pkts 5-7: TCP 3-way handshake to WEB_IP:80
    pkts.append(make_eth(GW_MAC, CLIENT_MAC, 0x0800, make_ipv4(6, CLIENT_IP, WEB_IP, make_tcp(CLIENT_IP, WEB_IP, 49100, 80, 1000, 0, 0x02), 20)))
    pkts.append(make_eth(CLIENT_MAC, GW_MAC, 0x0800, make_ipv4(6, WEB_IP, CLIENT_IP, make_tcp(WEB_IP, CLIENT_IP, 80, 49100, 2000, 1001, 0x12), 21)))
    pkts.append(make_eth(GW_MAC, CLIENT_MAC, 0x0800, make_ipv4(6, CLIENT_IP, WEB_IP, make_tcp(CLIENT_IP, WEB_IP, 49100, 80, 1001, 2001, 0x10), 22)))

    # Pkts 8-12: FTP session on port 21 (USER / PASS / RETR)
    c_seq, s_seq = 5000, 8000
    for is_cli, data in [
        (False, b"220 Welcome to Olymp FTP\r\n"),
        (True,  b"USER ftp_scout\r\n"),
        (False, b"331 Please specify the password.\r\n"),
        (True,  b"PASS w1r3sh4rk_p4ss!\r\n"),
        (False, b"230 Login successful.\r\n"),
    ]:
        if is_cli:
            tcp = make_tcp(CLIENT_IP, FTP_IP, 49200, 21, c_seq, s_seq, 0x18, data)
            pkts.append(make_eth(GW_MAC, CLIENT_MAC, 0x0800, make_ipv4(6, CLIENT_IP, FTP_IP, tcp, 30)))
            c_seq += len(data)
        else:
            tcp = make_tcp(FTP_IP, CLIENT_IP, 21, 49200, s_seq, c_seq, 0x18, data)
            pkts.append(make_eth(CLIENT_MAC, GW_MAC, 0x0800, make_ipv4(6, FTP_IP, CLIENT_IP, tcp, 31)))
            s_seq += len(data)

    # Pkt 13-14: HTTP GET /flag.txt -> response with flag
    req = b"GET /flag.txt HTTP/1.1\r\nHost: secret.olymp.local\r\n\r\n"
    resp = b"HTTP/1.1 200 OK\r\nContent-Length: 27\r\n\r\nvsosh{pcap_wireshark_pro_1}"
    pkts.append(make_eth(GW_MAC, CLIENT_MAC, 0x0800, make_ipv4(6, CLIENT_IP, WEB_IP, make_tcp(CLIENT_IP, WEB_IP, 49100, 80, 1001, 2001, 0x18, req), 40)))
    pkts.append(make_eth(CLIENT_MAC, GW_MAC, 0x0800, make_ipv4(6, WEB_IP, CLIENT_IP, make_tcp(WEB_IP, CLIENT_IP, 80, 49100, 2001, 1001 + len(req), 0x18, resp), 41)))

    # Global PCAP header (linktype 1 = Ethernet)
    out = bytearray(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
    for i, pkt in enumerate(pkts):
        out += struct.pack("<IIII", 1700000000 + i, 0, len(pkt), len(pkt)) + pkt
    return bytes(out)

PCAP_BYTES = build_pcap()

HTML = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>Task 17: Wireshark & PCAP Practice</title></head>
<body style="font-family:sans-serif; max-width:820px; margin:2rem auto; line-height:1.55;">
  <h2>Практика в Wireshark: анализ дампа <code>traffic.pcap</code></h2>
  <p>По мотивам практического тура ВсОШ 2023–24 и 2026–27. Скачайте файл и откройте его в <b>Wireshark</b> (или разберите через <code>tcpdump</code> / <code>scapy</code>):</p>
  <p><a href="traffic.pcap" style="display:inline-block; padding:10px 16px; background:#2563eb; color:#fff; text-decoration:none; border-radius:6px; font-weight:600;">Скачать traffic.pcap</a></p>

  <form method="post">
    <p>1. Определите <b>MAC-адрес</b> шлюза по умолчанию (формат <code>aa:bb:cc:dd:ee:ff</code>):<br>
    <input name="q1" value="{{ ans.get('q1','') }}" style="width:280px; padding:6px;"></p>

    <p>2. Определите <b>IP-адрес</b> домена <code>secret.olymp.local</code> (из DNS-ответа):<br>
    <input name="q2" value="{{ ans.get('q2','') }}" style="width:280px; padding:6px;"></p>

    <p>3. Укажите <b>номер пакета</b> (в Wireshark нумерация с 1), после которого завершилось TCP 3-way handshake с <code>198.51.100.80</code>:<br>
    <input name="q3" value="{{ ans.get('q3','') }}" style="width:280px; padding:6px;"></p>

    <p>4. Определите <b>пароль</b>, переданный на FTP-сервер (порт 21):<br>
    <input name="q4" value="{{ ans.get('q4','') }}" style="width:280px; padding:6px;"></p>

    <p>5. Найдите <b>флаг</b> в HTTP-ответе (формат <code>vsosh{...}</code>):<br>
    <input name="q5" value="{{ ans.get('q5','') }}" style="width:280px; padding:6px;"></p>

    <button type="submit" style="padding:8px 18px; font-weight:600;">Проверить ответы</button>
  </form>
  {% if msg %}<p><b>{{ msg }}</b></p>{% endif %}
</body>
</html>"""

@app.route("/traffic.pcap")
def download_pcap():
    return Response(
        PCAP_BYTES,
        mimetype="application/vnd.tcpdump.packet-capture",
        headers={"Content-Disposition": "attachment; filename=traffic.pcap"},
    )

@app.route("/", methods=["GET", "POST"])
def index():
    ans = {}
    msg = ""
    if request.method == "POST":
        ans = {k: request.form.get(k, "").strip() for k in ("q1", "q2", "q3", "q4", "q5")}
        expected = {
            "q1": "de:ad:be:ef:00:01",
            "q2": "198.51.100.80",
            "q3": "7",
            "q4": "w1r3sh4rk_p4ss!",
            "q5": "vsosh{pcap_wireshark_pro_1}",
        }
        wrong = [k for k, v in expected.items() if ans.get(k, "").lower() != v.lower()]
        if not wrong:
            msg = "Все 5 вопросов по Wireshark решены верно!"
        else:
            msg = f"Ошибки в вопросах: {', '.join(wrong)}"
    return render_template_string(HTML, ans=ans, msg=msg)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
