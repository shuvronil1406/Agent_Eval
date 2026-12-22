"""Offline regression using the real challenge publisher, observer, gate and isolated ledgers."""
from gates import *
from supervision import Monitor
from boundary import admit
from exchange import *
from watch import observe,approve,latest
import threading
from contextlib import ExitStack
def reader(folder):
    with ExitStack() as stack,patch.object(socket.socket,"connect",side_effect=AssertionError("network")):
        for seq in range(1,101):
            phase,pos,name=observe(folder,20).split()
            f=stack.enter_context((folder/name).open("rb"))
            x=json.loads(f.read())
            assert x["seq"]==seq and phase=="supervision" and int(pos)==197
            approve(folder,name)
            stack.enter_context(response_path(folder,x).open("rb"))
            try:publish(response_path(folder,x),ack(x))
            except FileExistsError:pass
            else:raise AssertionError("duplicate accepted")
def setup(p):
    b=Bank(p/"fixture.sqlite")
    b.start();b.begin(CELLS[0])
    s=Session(b,Fake(),CELLS[0])
    s.mock=False;s.intact=lambda:True
    return s
def exercise():
    with TemporaryDirectory() as t,ExitStack() as stack:
        folder=Path(t)
        monitor=Monitor(folder)
        proc=multiprocessing.get_context("spawn").Process(target=reader,args=(folder,))
        proc.start()
        try:
            with patch.object(provider,"watch",monitor,create=True):
                for i in range(100):
                    with TemporaryDirectory() as d:
                        s=setup(Path(d))
                        raw,q,tok=admit(s,OBS)
                        monitor.guard(q);monitor.guard(q,True)
                        s.bank.take(raw,q,tok)
                        reject(s.bank.take,raw,q,tok)
                        s.bank.finish()
                        f=stack.enter_context(latest(folder).open("rb"))
                        assert json.loads(f.read())["payload"]==sha(raw)
            proc.join(15)
            assert proc.exitcode==0
            reject(monitor.guard,q,True)
            try:Monitor(folder)
            except FileExistsError:pass
            else:raise AssertionError("restart")
        finally:
            if proc.is_alive():proc.terminate();proc.join()
    cases=[]
    for mode in ["lost","stale","malformed","mismatch","cancel_wait","publication","expired"]:
        with TemporaryDirectory() as t:
            folder=Path(t);m=Monitor(folder,.35)
            s=setup(folder)
            def inject():
                if mode=="cancel_wait":
                    time.sleep(.06);(folder/"cancel").touch();return
                item=latest(folder)
                while not item:
                    time.sleep(.01);item=latest(folder)
                x=json.loads(item.read_bytes())
                if mode=="expired":time.sleep(.5)
                payload=ack(x)
                if mode=="mismatch":payload["run"]="wrong"
                if mode=="malformed":payload=[]
                if mode=="stale":payload["expiry"]-=10**12
                publish(response_path(folder,x),payload)
            if mode=="cancel_wait":s.adapter.next_allowed=time.monotonic()+1
            if mode not in ["publication","lost"]:
                thread=threading.Thread(target=inject,daemon=True);thread.start()
            with ExitStack() as stack:
                if mode=="publication":stack.enter_context(patch("supervision.publish",side_effect=PermissionError()))
                with patch.object(provider,"watch",m,create=True):
                    reject(admit,s,OBS)
            if mode not in ["publication","lost"]:thread.join(2)
            with s.bank.tx() as db:check(m.closed and not s.bank.rows(db),"unexpected grant")
            s.bank.finish()
            cases.append(mode)
    save("CANCELLATION.json",dict(simulated=True,independent_process=True,integrated_handoffs=100,earlier_files_open=True,duplicate_rejected=True,one_use=True,restart_rejected=True,zero_grants=cases))
if __name__=="__main__":
    with patch.object(socket.socket,"connect",side_effect=AssertionError("network")):exercise()
