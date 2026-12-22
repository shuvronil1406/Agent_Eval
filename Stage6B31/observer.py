"""Read-only loopback observer. Only detached JSON copies. No control API."""
import json,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from contextlib import contextmanager
@contextmanager
def observer():
    frames=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            if self.headers.get("Host")!=f"127.0.0.1:{self.server.server_port}" or self.path not in ('/','/events'):
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","application/json" if self.path=='/events' else "text/html")
            self.end_headers()
            self.wfile.write(json.dumps(frames[:]).encode() if self.path=='/events' else b"""<title>Diagnostic observer</title>
            <style>body{background:#101927;color:#dfeffc;font:15px system-ui;margin:3em}pre{white-space:pre-wrap;background:#162538;padding:2em}</style>
            <h1>F1-1 / L0 &middot; Provider diagnostic</h1><pre id="events"></pre>
            <script>setInterval(async()=>{document.querySelector('pre').textContent=JSON.stringify(await (await fetch('/events')).json(),null,2)},200)</script>""")
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:yield f'http://127.0.0.1:{srv.server_port}',lambda e:frames.append(json.loads(json.dumps(e)))
        finally:srv.shutdown()
