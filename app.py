#!/usr/bin/env python3
"""Zero-dependency Telegram relay: /health /notify /send-file /queue"""
import base64, json, os, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def load_env():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    try:
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass
load_env()
OFFSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "offset.txt")

def tg(method, payload=None, multipart=None):
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}"
    if multipart:
        body, ctype = multipart
        req = urllib.request.Request(url, data=body, headers={"User-Agent":"muse-telegram-relay/1.0","Content-Type": ctype})
    else:
        req = urllib.request.Request(url, data=json.dumps(payload or {}).encode(),
            headers={"User-Agent":"muse-telegram-relay/1.0","Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

class H(BaseHTTPRequestHandler):
    def reply(self, code, body):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def authed(self):
        return self.headers.get("Authorization") == "Bearer " + os.environ.get("RELAY_SECRET", "\0")
    def do_GET(self):
        if self.path == "/health": return self.reply(200, {"status": "ok"})
        if self.path == "/queue":
            if not self.authed(): return self.reply(403, {"error": "unauthorized"})
            offset = int(open(OFFSET).read()) if os.path.exists(OFFSET) else 0
            code, body = tg("getUpdates", {"offset": offset, "timeout": 0})
            data = json.loads(body)
            updates = data.get("result", [])
            if updates:
                open(OFFSET, "w").write(str(updates[-1]["update_id"] + 1))
            return self.reply(code, {"ok": True, "updates": updates})
        return self.reply(404, {"error": "not found"})
    def do_POST(self):
        if self.path not in ("/notify", "/send-file"): return self.reply(404, {"error": "not found"})
        if not self.authed(): return self.reply(403, {"error": "unauthorized"})
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        try:
            if self.path == "/notify":
                code, body = tg("sendMessage", {"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": data["text"]})
            else:
                boundary = "----" + uuid.uuid4().hex
                raw = base64.b64decode(data["content_b64"])
                head = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{os.environ['TELEGRAM_CHAT_ID']}\r\n"
                        f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{data.get('caption','')}\r\n"
                        f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{data['filename']}\"\r\n"
                        f"Content-Type: application/octet-stream\r\n\r\n").encode()
                body = head + raw + f"\r\n--{boundary}--\r\n".encode()
                code, body = tg("sendDocument", multipart=(body, f"multipart/form-data; boundary={boundary}"))
            return self.reply(code, body)
        except Exception as e:
            return self.reply(502, {"error": str(e)})
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT") or os.environ.get("SERVER_PORT") or 8080)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
