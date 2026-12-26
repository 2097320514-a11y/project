from pathlib import Path
import json,threading,sys,webbrowser
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from local_brain import run, shutdown
HOST="127.0.0.1:18628"
URL="http://"+HOST
root=Path(__file__).resolve().parent
guard=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data):
        page=isinstance(data,bytes)
        if not page:data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",("text/html" if page else "application/json")+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self' data: blob:; script-src 'self' 'unsafe-inline' blob:; style-src 'self' 'unsafe-inline'; worker-src blob:; base-uri 'none'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get("Host")!=HOST or self.path not in ("/","/index.html","/local-status"):return self.send(404,{})
        if self.path=="/local-status":return self.send(200,{"local":True,"protocol":8,"rules11":True})
        self.send(200,(root/"index.html").read_bytes())
    def do_POST(self):
        if self.path not in ("/dm","/party") or self.headers.get("Host")!=HOST or self.headers.get("Origin")!=URL or self.headers.get("Content-Type")!="application/json":return self.send(403,{})
        n=int(self.headers.get("Content-Length",0))
        if not 0<n<100000:return self.send(413,{"error":"资料过长，请缩短本章。"})
        if not guard.acquire(False):return self.send(429,{"error":"上一回合尚未完成，请稍后再试。"})
        try:
            state=json.loads(self.rfile.read(n))
            if state.get("protocol")!=8:return self.send(409,{"error":"主持程序已更新，请刷新页面以启用本地模式。"})
            reply=run(state,self.path=="/party")
            self.send(200,reply)
        except Exception as ex:
            print(type(ex).__name__,str(ex)[:100],flush=True)
            self.send(502,{"error":"本机主持程序出现错误，未完成回合。请检查存档或重试。"})
        finally:guard.release()
if __name__=="__main__":
    class Local(ThreadingHTTPServer):allow_reuse_address=False
    try:app=Local(("127.0.0.1",18628),Handler)
    except OSError:
        print("Port 18628 in use. Open "+URL+" if the game is already running.")
        sys.exit(1)
    print("Local DM / Qwen3 4B   "+URL+"   Ctrl+C to stop",flush=True)
    if "--quiet" not in sys.argv:webbrowser.open(URL)
    try:app.serve_forever()
    finally:
        shutdown()
        app.server_close()
