from fixtures import *
from run import checkpoint
from pace import *
from health import Health
class Reply:
    status=429
    def __init__(self,**h):self.h=h
    def getheader(self,k):return self.h.get(k.lower())
l=Pace();l.limit=5
l.headers(Reply(**{'retry-after':'90','x-ratelimit-reset':'2m5s'}))
assert 124<l.wait_for(1)<=125 and l.limit==1
new=Pace();new.restore(json.loads(json.dumps(l.state())))
assert new.wait_for(1)>124
with patch.object(time,'monotonic',return_value=l.block_until+1):
    assert not l.wait_for(1)
    l.success()
    l.headers(Reply())
    assert l.wait_for(1)>=120 and not l.reason
    l.headers(Reply())
    assert l.reason
long=Pace();long.headers(Reply(**{'retry-after':'1900'}));assert long.reason
g=dict(id='test',payload='hash')
proof=dict(authority_verified=True,transmission='test',payload='hash',executed=False,generated=False,charged=False,resubmit_allowed=True)
assert [eligible(proof,g,i,'hash') for i in range(3)]==[True,True,False]
for k in proof:assert not eligible({a:b for a,b in proof.items() if a!=k},g,0,'hash')
assert not eligible(proof,g,0,'changed') and not eligible(dict(status=429),g,0,'hash')
with TemporaryDirectory() as t:
    h=Health(Path(t),'test');m,w=h.last
    assert h.sample(m+6,w+6,w+6)==1
    assert reject(h.sample,m+27,w+27,w+6)
    mon=Monitor(Path(t));(Path(t)/'cancel').touch();assert reject(mon.wait,120)
    group=[cell(r,i+1,'QP206') for i,r in enumerate([r for r in schedule() if r['split']=='pilot-exposed'][:5])]
    class Rate(Fake):
        def send(self,b,raw,q,t):
            b.take(raw,q,t);self.telemetry=self.turn.sent(q);self.turn.headers(Reply())
            return 429,dict(error=dict(code=429)),None
    b,a=init(Path(t),group);adapters=iter([Rate(),Fake(),Rate(),Fake(),Fake()])
    result=a.wave(group,Path(t),lambda:next(adapters))
    assert sum(bool(x.get('censored')) for x in result)==2 and not a.stop.is_set()
    checkpoint(b,group,Path(t))
    assert reject(b.claim,group[0])
    b.finish()
save('RATE_TEST.json',dict(simulated=True,tests=['two interrupted, three complete','jitter and resets','third sustained stop','restore cooldown','suspension','cancellation','verified proof two maximum','ambiguous forbidden','sealed checkpoint']))

