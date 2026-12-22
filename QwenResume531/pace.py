import time,math,re,secrets
from email.utils import parsedate_to_datetime
from collections import deque
def seconds(value):
    if not value:return 0
    v=str(value).strip().lower()
    try:
        if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',v):
            n=float(v)
            if n>1e12:n/=1000
            return max(0,math.ceil(n-time.time() if n>1e9 else n))
        if re.fullmatch(r'(?:[0-9.]+(?:ms|s|m|h))+',v):
            return math.ceil(sum(float(x)*{'ms':.001,'s':1,'m':60,'h':3600}[u] for x,u in re.findall(r'([0-9.]+)(ms|s|m|h)',v)))
        return max(0,math.ceil(parsedate_to_datetime(v).timestamp()-time.time()))
    except Exception:return 0
def safe_headers(r):
    result={}
    for prefix in ('x-ratelimit-','ratelimit-'):
        for kind in ('limit','remaining','reset'):
            for suffix in ('','-requests','-tokens'):
                k=prefix+kind+suffix;v=r.getheader(k)
                if v is not None:
                    if kind=='reset':result[k]=seconds(v)
                    elif str(v).isdigit():result[k]=int(v)
    v=r.getheader('Retry-After')
    if v is not None:result['retry-after']=seconds(v)
    return result
class Pace:
    def __init__(self):
        self.window=deque();self.rpm=30;self.tpm=120000;self.limit=1;self.block_until=0;self.congested=False;self.gap=12
        self.rates=[];self.count=0;self.stable=0;self.incident=0;self.reason=None;self.deadline=None
    def wait_for(self,tokens):
        now=time.monotonic()
        while self.window and self.window[0][0]+60<=now:self.window.popleft()
        if tokens>self.tpm:raise ValueError('published token quota')
        until=max(self.block_until,self.window[-1][0]+self.gap if self.window else 0)
        if len(self.window)>=self.rpm or sum(v for _,v in self.window)+tokens>self.tpm:until=max(until,self.window[0][0]+60.1)
        return max(0,until-now)
    def headers(self,r):
        h=safe_headers(r);now=time.monotonic();self.count+=1
        for k,v in h.items():
            if 'limit-limit-' in k and v>0:
                if k.endswith('requests'):self.rpm=min(self.rpm,v)
                if k.endswith('tokens'):self.tpm=min(self.tpm,v)
        reset=max([v for k,v in h.items() if 'reset' in k]+[0])
        if any(v==0 for k,v in h.items() if 'remaining' in k):self.block_until=max(self.block_until,now+max(60,reset))
        if r.status==429:
            self.rates.append(self.count);self.limit=1;self.congested=True;self.stable=0;self.incident+=1
            self.gap=min(180,max(15,self.gap*2))
            delay=max(reset,h.get('retry-after',0),min(1500,60*2**min(5,self.incident-1))+secrets.randbelow(16))
            self.block_until=max(self.block_until,now+delay)
            if len(self.rates)>=3 and self.rates[-1]-self.rates[-3]<10:self.reason='three rejections in ten responses'
            if len(self.rates)>=4 and self.rates[-1]-self.rates[-4]<40:self.reason='four rejections in forty responses'
        if self.block_until-now>1800:self.reason='provider delay above 30 minutes'
        if self.block_until>now:self.deadline=time.time()+self.block_until-now
        return h
    def restore(self,state):
        for k in ('deadline','gap','limit','stable','count','rates','reason','incident','rpm','tpm'):setattr(self,k,state[k])
        self.block_until=time.monotonic()+max(0,(self.deadline or 0)-time.time())
        self.congested=bool(self.incident)
    def success(self):
        if time.monotonic()<self.block_until:return
        self.stable+=1
        if self.stable%4==0:self.gap=max(2,self.gap*.75)
        if self.stable%8==0:
            self.limit=min(self.rpm,5,self.limit+1);self.incident=0;self.congested=False
    def state(self):
        return dict(deadline=self.deadline,gap=self.gap,limit=self.limit,stable=self.stable,count=self.count,rates=self.rates,reason=self.reason,incident=self.incident,rpm=self.rpm,tpm=self.tpm)
def eligible(proof,grant,attempt,context):
    return bool(proof and proof.get('authority_verified') is True and proof.get('transmission')==grant['id'] and proof.get('payload')==grant['payload']==context and all(proof.get(k) is False for k in ('executed','generated','charged')) and proof.get('resubmit_allowed') is True and 0<=attempt<2)
