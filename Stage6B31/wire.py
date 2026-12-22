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
        conn=http.client.HTTPSConnection("openrouter.ai",timeout=25)
        try:
            bank.take(raw,q,t)
            conn.request("POST","/api/v1/chat/completions",raw,headers={"Authorization":"Bearer "+secret,"Content-Type":"application/json"})
            r=conn.getresponse()
            return r.status,clean(r.read(2000000),secret),r.getheader("Retry-After")
        finally:conn.close()
    def bill(self,generation):
        if not re.fullmatch("gen-[a-zA-Z0-9_-]+",generation):raise Blocked("generation")
        for delay in (1,3,6,10):
            time.sleep(delay)
            status,data=provider.get("generation?id="+quote(generation),True)
            if status==200 and data.get("total_cost") is not None:return data
            if status not in (200,404):break
        return {}
    def rejection(self,status,body):
        # No independent evidence of *absence* is provided by an HTTP code.
        return False

