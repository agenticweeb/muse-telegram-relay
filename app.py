import json, os, base64, uuid, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
BASE=os.path.dirname(os.path.abspath(__file__))
def load_env():
    try:
        for line in open(os.path.join(BASE,".env")):
            line=line.strip()
            if line and not line.startswith("#") and "=" in line:
                k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))
    except FileNotFoundError: pass
load_env()
def tg(method,payload=None,raw=None,ctype="application/json"):
    data=raw if raw is not None else json.dumps(payload or {}).encode()
    req=urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}",data=data,headers={"Content-Type":ctype,"User-Agent":"muse-telegram-relay/1.0"})
    with urllib.request.urlopen(req,timeout=30) as r: return r.status,r.read()
def offset():
    try: return int(open(os.path.join(BASE,"offset.txt")).read().strip())
    except Exception: return 0
def updates(advance=False):
    q=urllib.parse.urlencode({"offset":offset(),"timeout":0})
    req=urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getUpdates?{q}",headers={"User-Agent":"muse-telegram-relay/1.0"})
    with urllib.request.urlopen(req,timeout=30) as r: data=json.loads(r.read())
    items=[u for u in data.get("result",[]) if str((u.get("message") or {}).get("chat",{}).get("id"))==str(os.environ.get("TELEGRAM_CHAT_ID",""))]
    if advance and data.get("result"):
        open(os.path.join(BASE,"offset.txt"),"w").write(str(max(u["update_id"] for u in data["result"])+1))
    return items
class H(BaseHTTPRequestHandler):
    def send_json(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def auth(self): return bool(os.environ.get("RELAY_SECRET")) and self.headers.get("Authorization")=="Bearer "+os.environ["RELAY_SECRET"]
    def do_GET(self):
        if self.path=="/health": return self.send_json(200,{"status":"ok"})
        slug=os.environ.get("PING_SLUG","")
        if self.path.startswith("/ping/"):
            if not slug or self.path!="/ping/"+slug: return self.send_json(404,{"error":"not found"})
            try: return self.send_json(200,{"pending":bool(updates(False))})
            except Exception as e: return self.send_json(502,{"ok":False,"error":str(e)})
        if self.path=="/queue":
            if not self.auth(): return self.send_json(403,{"error":"unauthorized"})
            try:
                msgs=[{"update_id":u["update_id"],"text":(u.get("message") or {}).get("text",""),"date":(u.get("message") or {}).get("date")} for u in updates(True)]
                return self.send_json(200,{"ok":True,"messages":msgs})
            except Exception as e: return self.send_json(502,{"ok":False,"error":str(e)})
        return self.send_json(404,{"error":"not found"})
    def do_POST(self):
        if self.path not in ("/notify","/send-file") or not self.auth(): return self.send_json(403,{"error":"unauthorized"})
        try:
            data=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
            if self.path=="/notify":
                code,body=tg("sendMessage",{"chat_id":os.environ["TELEGRAM_CHAT_ID"],"text":data["text"]})
            else:
                fn=os.path.basename(data["filename"]).replace('"',"").replace("\r","").replace("\n","")
                caption=str(data.get("caption","")).replace("\r"," ").replace("\n"," ")
                boundary="----"+uuid.uuid4().hex; raw=base64.b64decode(data["content_b64"])
                body=(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{os.environ['TELEGRAM_CHAT_ID']}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{fn}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode()+raw+f"\r\n--{boundary}--\r\n".encode()
                code,body=tg("sendDocument",raw=body,ctype=f"multipart/form-data; boundary={boundary}")
        except Exception as e:
            return self.send_json(502,{"ok":False,"error":str(e)})
        self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass
if __name__=="__main__":
    port = int(os.environ.get("APP_PORT") or os.environ.get("SERVER_PORT") or os.environ.get("PORT") or 8080)
    ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
