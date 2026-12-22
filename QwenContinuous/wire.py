import provider, time, json, http.client, re
from decimal import Decimal
from urllib.parse import quote
from transport import Blocked

def clean(data,secret):
    if secret.encode() in data:raise Blocked("credential echo")
    obj=json.loads(data,parse_float=Decimal)
    if secret in json.dumps(obj,ensure_ascii=False,default=str):raise Blocked("credential echo")
    return obj

import socket,ssl
def connect():
    conn=http.client.HTTPSConnection("openrouter.ai",timeout=10,context=ssl.create_default_context())
    try:
        conn.connect()
        sock=conn.sock
        sock.settimeout(60)
        sock.setsockopt(socket.SOL_SOCKET,socket.SO_KEEPALIVE,1)
        if hasattr(socket,"SIO_KEEPALIVE_VALS"):sock.ioctl(socket.SIO_KEEPALIVE_VALS,(1,5000,2000))
        elif hasattr(socket,"TCP_KEEPIDLE"):sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_KEEPIDLE,5)
        conn.auto_open=0
        return conn
    except BaseException:
        conn.close();raise
class Wire:
    conn=None
    locked=False
    def unlock(self):
        if self.locked:self.locked=False;self.turn.gate.release()
    def prepare(self):
        start=time.monotonic()
        for attempt in range(2):
            self.turn.check()
            try:
                self.conn=connect();break
            except ssl.SSLError:raise
            except (TimeoutError,ConnectionError,socket.gaierror):
                if attempt:raise
                self.turn.pause(1)
        self.setup=round((time.monotonic()-start)*1000,2)
    def close(self):
        if self.conn:self.conn.close();self.conn=None

    def metadata(self):return provider.metadata()
    def send(self,bank,raw,q,t):
        from control import Bank
        if type(bank) is not Bank or bank._scope!="actual" or not provider.permitted():raise Blocked("disabled")
        secret=provider.key()
        if not secret:raise Blocked("authentication")
        conn=self.conn
        if conn is None or conn.sock is None:raise Blocked("no TLS session")
        try:
            bank.take(raw,q,t)
            self.turn.check()
            provider.watch.final()
            self.turn.before_send()
            self.post(conn,raw,secret)
            self.telemetry=self.turn.sent(q)
            self.unlock()
            self.telemetry.update(setup_ms=self.setup,phase="headers")
            return self.receive(conn,secret)
        finally:self.close()
    def post(self,conn,raw,secret):
            conn.request("POST","/api/v1/chat/completions",raw,headers={"Authorization":"Bearer "+secret,"Content-Type":"application/json","Connection":"close"})
    def receive(self,conn,secret):
            r=conn.getresponse()
            self.telemetry.update(http_status=r.status,phase="body",header_ms=round((time.time()-self.telemetry["sent_at"])*1000,2))
            self.turn.headers(r)
            self.reset_after=0
            if r.status==429 and r.getheader("X-RateLimit-Reset"):
                import math
                v=float(r.getheader("X-RateLimit-Reset"))
                self.reset_after=max(0,math.ceil((v/1000 if v>10**12 else v)-time.time() if v>10**9 else v))
            return r.status,clean(r.read(2000000),secret),r.getheader("Retry-After")

