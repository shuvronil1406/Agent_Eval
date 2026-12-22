from cancellation import setup,OBS,admit,Monitor,provider,patch,Path,TemporaryDirectory,Blocked,save,threading,time,socket,port,reject
from health import Health
from watch import tick,observe,approve
from multiprocessing import get_context
def supervise(folder):
    tick(folder)
    _,_,name=observe(folder,6,True).split()
    approve(folder,name)
def test():
    for mode in ('idle','disconnected','jump','back','pause'):
        h=Health(Path('.'),'fixture')
        h.last=(0,0)
        h.start=0
        if mode=='idle':
            for n in range(1,3226):assert h.sample(n,n,n-n%5)==0
        elif mode=='pause':assert h.sample(3225,3225,3225)==1
        else:reject(h.sample,3225,{'jump':3300,'back':3100}.get(mode,3225),0 if mode=='disconnected' else 3225)
    cases=[]
    for mode in ['healthy','lost','pause_after_ack','browser','cancel','heartbeat_only']:
        with TemporaryDirectory() as t:
            f=Path(t)
            m=Monitor(f,4 if mode!='heartbeat_only' else .3)
            m.enable()
            try:
                tick(f)
                s=setup(f)
                with patch.object(provider,'watch',m,create=True):
                    if mode=='heartbeat_only':
                        reject(admit,s,OBS)
                        assert not s.bank.monitor()
                    else:
                        with m.health.lock:
                            a,b=m.health.last
                            m.health.last=(a-3225,b-3225)
                        p=get_context('spawn').Process(target=supervise,args=(f,))
                        p.start()
                        raw,q,tok=admit(s,OBS)
                        p.join(6)
                        assert p.exitcode==0 and m.ready_epoch==1
                        m.guard(q,True)
                        if mode=='healthy':
                            m.final()
                            s.bank.take(raw,q,tok)
                            reject(m.guard,q)
                        elif mode=='browser':
                            with port.runner.Browser() as browser:
                                page=browser.browser.new_page()
                                m.context=lambda:not page.is_closed()
                                page.close()
                                reject(m.final)
                        else:
                            if mode=='cancel':(f/'cancel').touch()
                            if mode=='lost':
                                import os
                                os.utime(m.health.peer,(time.time()-30,)*2)
                            if mode=='pause_after_ack':
                                with m.health.lock:
                                    a,b=m.health.last
                                    m.health.last=(a-10,b-10)
                            reject(m.final)
                    s.bank.finish()
                    cases.append(mode)
            finally:m.health.stop.set()
    save('HEALTH_TESTS.json',dict(simulated=True,integrated=cases,idle_seconds=3225,clock_changes_blocked=True))
if __name__=='__main__':
    original=socket.socket.connect
    def local(self,addr):
        if addr[0] not in ('127.0.0.1','::1'):raise AssertionError('network')
        return original(self,addr)
    with patch.object(socket.socket,'connect',local):test()
