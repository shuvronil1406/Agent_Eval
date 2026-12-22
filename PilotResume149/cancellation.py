from gates import *
from supervision import Monitor
import threading
from boundary import admit
def offline():
    from watch import observe
    cases=[]
    for mode in ("cancel_pacing","lost_after_pacing","lost_before_grant"):
        with TemporaryDirectory() as t:
            path=Path(t)
            b=Bank(path/"fixture.sqlite")
            b.start();b.begin(CELLS[0])
            adapter=Fake()
            s=Session(b,adapter,CELLS[0])
            s.mock=False
            s.intact=lambda:True
            m=Monitor(path,.2)
            adapter.next_allowed=time.monotonic()+(.4 if mode!="lost_before_grant" else 0)
            if mode=="cancel_pacing":
                timer=threading.Timer(.05,lambda:(path/"cancel").touch())
                timer.start()
            with patch.object(provider,"watch",m,create=True),patch.object(b,"reserve",side_effect=AssertionError("unauthorized grant")) as reserve:
                reject(admit,s,OBS)
                check(m.closed and not reserve.called,"fail closed")
                if mode=="cancel_pacing":timer.join()
                reject(m.guard,"payload")
            with b.tx() as d:check(not b.rows(d),"no grant")
            b.finish()
            reject(Bank(b._file).start)
            cases.append(mode)
    with TemporaryDirectory() as t:
        m=Monitor(Path(t))
        m.ticket=("p",time.monotonic()+3)
        m.guard("p",True);reject(m.guard,"p")
        m=Monitor(Path(t));m.ticket=("p",time.monotonic()+3)
        reject(m.guard,"other",True)
    with TemporaryDirectory() as t:
        folder=Path(t)
        m=Monitor(folder,.5)
        th=threading.Thread(target=m.pulse,args=("supervision","payload"))
        th.start()
        code=observe(folder,.3).split()[-1]
        (folder/("ack-"+code)).touch()
        th.join()
        m.guard("payload",True)
        reject(m.pulse,"supervision","payload")
        reject(m.guard,"payload")
        cases.append("stale_ack")
    save("CANCELLATION.json",dict(simulated=True,zero_grants=cases,one_use=True,wrong_payload_blocked=True))
if __name__=="__main__":offline()
