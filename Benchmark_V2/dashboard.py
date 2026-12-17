"""Loopback-only observer. No external inference endpoint."""
from reports import *
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from collections import deque
from secrets import token_hex

def public(e):
    return {k:v for k,v in e.items() if k not in {'seed','before_hash','after_hash','receipt_hash','last_state_hash','variant','authorization_id'}}
class Console:
    def __init__(self,base):
        self.base=base
        base.mkdir(exist_ok=True,parents=True)
        self.events=deque(maxlen=10000)
        self.seq=0
        self.lock=threading.Lock()
        self.status='idle'
        self.current=''
        self.token=token_hex(24)
    def emit(self,e):
        with self.lock:
            self.seq+=1
            self.events.append((self.seq,public(e)))
    def control(self):
        while self.status=='paused':time.sleep(.08)
        return 'stop' if self.status=='stopping' else None
    def task(self,f,only_report):
        try:
            if only_report:
                report(f)
                index(self.base)
            else:execute(f,self.emit,self.control)
            self.status='complete' if (f/'complete').exists() else 'interrupted'
        except Exception as exc:
            self.status='error: '+type(exc).__name__
    def folder(self,identifier):
        if not re.fullmatch('[0-9a-f]{32}',identifier):raise ValueError('id')
        if self.base==RESULTS and (PREVIOUS/identifier).exists():return PREVIOUS/identifier
        if self.base==RESULTS and (ARCHIVE/identifier).exists():return ARCHIVE/identifier
        return self.base/identifier
    def command(self,q):
        with self.lock:
            cmd=q['cmd']
            if cmd=='pause' and self.status=='running':self.status='paused'
            elif cmd=='resume' and self.status=='paused':self.status='running'
            elif cmd=='stop' and self.status in ('paused','running'):self.status='stopping'
            elif self.status in ('paused','running','stopping','reporting'):raise ValueError('busy')
            else:
                if cmd=='start':
                    p=plan(q['mode'],q['configs'],q.get('ids'),q['levels'],int(q['trials']),q['budget'])
                    f=prepare(p,self.base)
                elif cmd in ('resume','report'):f=self.folder(q['experiment'])
                else:raise ValueError('control')
                if f.parent in (ARCHIVE,PREVIOUS):raise ValueError('read-only archive')
                self.current=f.name
                self.status='reporting' if cmd=='report' else 'running'
                threading.Thread(target=self.task,args=(f,cmd=='report'),daemon=True).start()
    def archive(self):
        return [dict(id=f.parent.name,version=load(f.parent).get('version','2.0.0'),mode=load(f.parent)['mode'],complete=(f.parent/'complete').exists()) for f in sorted([*self.base.glob('*/manifest.json'),*(PREVIOUS.glob('*/manifest.json') if self.base==RESULTS else []),*(ARCHIVE.glob('*/manifest.json') if self.base==RESULTS else [])],key=lambda f:-f.stat().st_mtime)]
def server(port=8765,base=RESULTS):
    app=Console(base)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def allowed(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
        def reply(self,data,kind='application/json'):
            b=(data if isinstance(data,str) else encode(data)).encode()
            self.send_response(200)
            self.send_header('Content-Type',kind+'; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Content-Length',str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        def do_POST(self):
            if not self.allowed() or self.path!='/command' or self.headers.get('Origin')!='http://'+self.headers['Host'] or self.headers.get('X-Session')!=app.token:return self.send_error(403)
            try:
                n=int(self.headers['Content-Length'])
                if not 0<n<65536:raise ValueError()
                app.command(json.loads(self.rfile.read(n)))
                self.reply({'id':app.current})
            except Exception:self.send_error(400,'Invalid selection or active job')
        def do_GET(self):
            if not self.allowed():return self.send_error(403)
            u=urlsplit(self.path)
            args=parse_qs(u.query)
            try:
                if u.path=='/':return self.reply((ROOT/'dashboard.html').read_text(encoding='utf8').replace('@SESSION@',app.token),'text/html')
                if u.path=='/config':return self.reply(dict(tasks=list(TASKS),models=[dict(id=m['config_id'],name=m['display_name'],reason=m['reasoning_effective'] or 'unknown') for m in models().values()]))
                if u.path=='/archive':return self.reply(app.archive())
                if u.path=='/stream':
                    self.send_response(200)
                    self.send_header('Content-Type','text/event-stream')
                    self.send_header('Cache-Control','no-cache')
                    self.end_headers()
                    cursor=int(self.headers.get('Last-Event-ID') or 0)
                    while True:
                        with app.lock:
                            chunk=[(i,e) for i,e in app.events if i>cursor][:200]
                        gap=bool(chunk and chunk[0][0]>cursor+1)
                        if chunk:cursor=chunk[-1][0]
                        data=encode(dict(status=app.status,id=app.current,gap=gap,events=[e for _,e in chunk]))
                        self.wfile.write(f'id: {cursor}\ndata: {data}\n\n'.encode())
                        self.wfile.flush()
                        time.sleep(.25)
                f=app.folder(args['id'][0])
                if u.path=='/report':
                    builds=sorted(f.glob('reports/*/index.html'),key=lambda x:x.stat().st_mtime)
                    name=args.get('page',['index.html'])[0]
                    if name in ('finance.csv','finance.json','interrupted.json'):
                        return self.reply((builds[-1].parent/name).read_text(encoding='utf8'),'text/csv' if name.endswith('csv') else 'application/json')
                    if not re.fullmatch('[a-zA-Z0-9_-]+[.]html',name):raise ValueError()
                    html=(builds[-1].parent/name).read_text(encoding='utf8').replace('href="','href="/report?id='+f.name+'&amp;page=')
                    return self.reply(html,'text/html')
                if u.path=='/queue':
                    p=load(f)
                    partial=[dict(id=x.stem,job=p['jobs'][json.loads(x.read_bytes())['cursor']]) for x in sorted(f.glob('interrupted/*.json'))]
                    finance=financials(f,p) if f.parent in (ARCHIVE,PREVIOUS) or (f/'runs').exists() else {}
                    return self.reply(dict(interrupted=partial,modes={k:v.get('reasoning_effective') or 'unknown' for k,v in p['models'].items()},finance=finance,jobs=p['jobs'],completed=len(list(saved(f))),partial=len(list(f.glob('interrupted/*.json'))),budget=p['budget']))
                if u.path=='/replay':
                    ix=int(args['i'][0])
                    if ix<0:
                        cp=sorted(f.glob('interrupted/*.json'))[-ix-1]
                        path=f/json.loads(cp.read_bytes())['path']
                    else:path=list(saved(f))[ix]
                    return self.reply([public(e) for e in replay(path)])
                self.send_error(404)
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
            except Exception:self.send_error(409,'Incomplete or unavailable recording')
    srv=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    srv.app=app
    return srv
