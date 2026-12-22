"""Serve just the sanitized single-file replay over loopback."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
class Viewer(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path!="/" or self.headers.get("Host")!="127.0.0.1:8631":return self.send_error(404)
        content=Path(__file__).with_name("LIVE_DIAGNOSTIC_REPORT.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(content)))
        self.end_headers()
        self.wfile.write(content)
if __name__=="__main__":
    with HTTPServer(("127.0.0.1",8631),Viewer) as server:
        print("http://127.0.0.1:8631/",flush=True)
        server.serve_forever()

