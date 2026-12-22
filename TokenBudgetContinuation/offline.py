from budget import *
from tempfile import TemporaryDirectory
from unittest.mock import patch
import socket
class Fake:
    def metadata(self):
        x=readj(ROOT.parent/'Stage6B31/METADATA.json')
        return dict(x,utc_epoch=time.time(),catalog=dict(x['catalog'],verified_epoch=time.time())),Decimal(1)
    def send(self,b,raw,q,t):
        b.take(raw,q,t)
        try:b.take(raw,q,t)
        except Blocked:pass
        else:raise AssertionError('reuse')
        g='gen-fixture-'+str(q['slot'])
        self.record=dict(id=g,model=q['mapping']['canonical'],provider_name='DeepInfra',total_cost='.00001',service_tier='default')
        return 200,dict(id=g,provider='DeepInfra',model=q['model'],usage=dict(prompt_tokens=40,completion_tokens=10,total_tokens=50,cost='.00001',completion_tokens_details=dict(reasoning_tokens=int(q['cid']=='M5'))),choices=[dict(message=dict(content='{"action":"wait"}'),finish_reason='stop')]),None
    def bill(self,g):return self.record
def test():
    items,targets,doc=compile_plan()
    with TemporaryDirectory() as t,patch.object(socket.socket,'connect',side_effect=AssertionError('network')):
        b=Bank(Path(t)/'fixture.sqlite')
        b.plan=sha(encode(doc));b.targets=targets;b.start()
        try:b.start()
        except Blocked:pass
        else:raise AssertionError('restart')
        try:request(b,Fake(),items[1],1,False)
        except Blocked:pass
        else:raise AssertionError('context mismatch')
        data=[request(b,Fake(),items[j%12],j+1,False) for j in range(len(targets))]
        assert passes(data[:12]) and not passes(data[:11]) and not passes([dict(data[0],length=True)]+data[1:12])
        with b.tx() as db:assert len(b.rows(db))==24 and exposure(b.rows(db))==240000
        b.finish()
    save('PLAN.json',doc)
    save('TEST.json',dict(simulated=True,slots=24,reuse_blocked=True,changed_context_blocked=True,restart_blocked=True,plan=b.plan))
if __name__=='__main__':test()
