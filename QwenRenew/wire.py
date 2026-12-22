import provider, time, json, http.client, re
from decimal import Decimal
from urllib.parse import quote
from transport import Blocked

def clean(data,secret):
    if secret.encode() in data:raise Blocked("credential echo")
    obj=json.loads(data,parse_float=Decimal)
    if secret in json.dumps(obj,ensure_ascii=False,default=str):raise Blocked("credential echo")
    return obj

class Wire:
    def metadata(self):return provider.metadata()
    def send(self,bank,raw,q,t):
        from control import Bank
        if type(bank) is not Bank or bank._scope!="actual" or not provider.permitted():raise Blocked("disabled")
        secret=provider.key()
        if not secret:raise Blocked("authentication")
        conn=http.client.HTTPSConnection("openrouter.ai",timeout=60)
        try:
            bank.take(raw,q,t)
            self.turn.check()
            provider.watch.final()
            self.turn.before_send()
            conn.request("POST","/api/v1/chat/completions",raw,headers={"Authorization":"Bearer "+secret,"Content-Type":"application/json"})
            self.telemetry=self.turn.sent(q)
            r=conn.getresponse()
            self.turn.headers(r)
            self.reset_after=0
            if r.status==429 and r.getheader("X-RateLimit-Reset"):
                import math
                v=float(r.getheader("X-RateLimit-Reset"))
                self.reset_after=max(0,math.ceil((v/1000 if v>10**12 else v)-time.time() if v>10**9 else v))
            return r.status,clean(r.read(2000000),secret),r.getheader("Retry-After")
        finally:conn.close()
