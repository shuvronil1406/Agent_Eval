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
from channel import connect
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
            self.streaming=json.loads(raw)["stream"]
            self.post(conn,raw,secret)
            self.telemetry=self.turn.sent(q)
            self.unlock()
            self.telemetry.update(setup_ms=self.setup,phase="headers")
            return self.receive(conn,secret)
        finally:self.close()
    def post(self,conn,raw,secret):
        conn.post(raw,secret)
    def receive(self,conn,secret):
        r,data=conn.read(self.telemetry,self.turn.headers)
        from pace import safe_headers
        self.telemetry['quota_headers']=safe_headers(r)
        self.reset_after=max([v for k,v in self.telemetry['quota_headers'].items() if 'reset' in k]+[0])
        self.telemetry['streamed']=self.streaming
        if self.streaming and r.status==200:
            from delivery import reconstruct
            if secret.encode() in data:raise Blocked('credential echo')
            obj=reconstruct(data)
            if secret in json.dumps(obj,default=str):raise Blocked('credential echo')
        else:obj=clean(data,secret)
        if r.status==429:
            err=obj.get('error') or {}
            meta=err.get('metadata') or {}
            source=meta.get('provider_name')
            self.telemetry.update(rate_source=source if source in ('DeepInfra','OpenRouter') else 'unknown',rate_code=str(err.get('code'))=='429',rate_body_bytes=len(data))
        for choice in obj.get('choices') or []:
            msg=choice.get('message') or {}
            for k in ('reasoning','reasoning_details','reasoning_content'):msg.pop(k,None)
        return r.status,obj,r.getheader('Retry-After')
