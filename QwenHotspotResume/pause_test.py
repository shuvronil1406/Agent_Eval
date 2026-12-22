from fixtures import *
import billing
with TemporaryDirectory() as t:
    b,a=init(Path(t),matrix()[0][:1]);b.turn=a
    h=sha(b'gen-mock');x=dict(slot=1,generation_hash=h)
    seq=iter([404,429,503,200,200])
    def fetch(g,left):
        status=next(seq)
        if status==200 and len(delays)==3:raise OSError('disconnect')
        return status,dict(id=g,total_cost='0.00001',model='mock',provider_name='mock',native_tokens_prompt=5,native_tokens_completion=10),0
    delays=[];now=[time.time()]
    def advance(t):
        assert h in a.pending
        delays.append(round(t));now[0]+=t+.01
    with patch.object(billing.time,'time',lambda:now[0]),patch.object(billing.time,'sleep',advance),patch.object(billing,'validate',lambda *args:None),patch.object(identity,'project',lambda *args:{}):
        assert billing.poll(b,x,'gen-mock',fetch)['id']=='gen-mock'
    assert delays==[2,4,8,16]
    a.freeze('another')
    def try_send():
        a.permit();a.gate.release();return True
    with ThreadPoolExecutor(1) as pool:
        f=pool.submit(try_send);time.sleep(.1);assert not f.done()
        a.unfreeze(h);time.sleep(.1);assert not f.done()
        a.unfreeze('another');assert f.result(2)
    with b.tx() as d:
        assert d.execute('select count(*) from readsqwtrialr11').fetchone()[0]==5
        assert d.execute('select count(*) from qreqr11').fetchone()[0]==0
    b.finish()
save('BILLING_TEST.json',dict(simulated=True,backoff=delays,reads=5,posts=0,blocked_until_both_cleared=True))
