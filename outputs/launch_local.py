"""Launch the local game, reusing the existing local-only instance when available."""
from pathlib import Path
import json, urllib.request, webbrowser, threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import runpy
root=Path(__file__).resolve().parent
URL="http://127.0.0.1:18628"
def running():
    try:
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(URL+"/local-status",timeout=1) as res:
            return json.load(res).get("protocol")==8
    except (OSError,ValueError):
        return False
class Archive(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/","/index.html") or self.headers.get("Host")!="127.0.0.1:18627":
            return self.send_error(404)
        page=(root/"index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self' data: blob:; script-src 'self' 'unsafe-inline' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Content-Length",str(len(page)))
        self.end_headers()
        self.wfile.write(page)
if __name__=="__main__":
    if running():
        webbrowser.open(URL)
    else:
        try:
            archive=ThreadingHTTPServer(("127.0.0.1",18627),Archive)
            threading.Thread(target=archive.serve_forever,daemon=True).start()
        except OSError:pass
        runpy.run_path(str(root/"dm.py"),run_name="__main__")
