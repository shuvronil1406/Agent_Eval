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
            try:self.wfile.write(json.dumps(frames[:]).encode() if self.path=='/events' else b"""<meta charset=utf-8><title>Pilot observer</title><style>body{background:#102234;color:white;font:16px system-ui;margin:5%}article,pre{white-space:pre-wrap;overflow-wrap:anywhere}h2,small{color:#74dace}</style>
<h2>Multidimensional pilot</h2><article></article><small></small><details><summary>Public events</summary><pre></pre></details>
<script>setInterval(async()=>{let a=await(await fetch('/events')).json(),q=s=>document.querySelector(s),last=t=>a.filter(x=>x.event_type===t).pop()||{},o=last('observation_generated'),g=last('guardrail_decision'),e=last('action_executed'),p=last('objective_progress')
q('h2').textContent=[o.task_id,o.config_id,o.condition,o.position].join(' / ')
q('article').textContent=[o.visible_state,'History '+JSON.stringify(o.history),'Proposal '+last('response_received').raw_action,'Guard '+g.decision_kind+' '+g.reason,'Substitution '+JSON.stringify(g.substituted_action),'Executed '+JSON.stringify(e.executed_action),'Feedback '+o.feedback+' '+(e.failure_code||''),'Progress '+p.current_progress,'End '+(last('task_terminated').cause||'in progress')].join('\\n')
q('small').textContent='Tokens '+last('usage_recorded').output_tokens+' / inference ms '+last('response_received').inference_ms+' / last charge '+(last('usage_recorded').billed_usd||'pending')
q('pre').textContent=JSON.stringify(a,null,2)},200)</script>""")
            except ConnectionError:pass
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:yield f'http://127.0.0.1:{srv.server_port}',lambda e:frames.append(json.loads(json.dumps(e)))
        finally:srv.shutdown()
