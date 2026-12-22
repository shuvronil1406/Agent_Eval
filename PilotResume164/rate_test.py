from gates import *
from unittest.mock import patch
def exercise():
    import socket
    orig=socket.socket.connect
    def local(s,addr):
        if addr[0] not in ("127.0.0.1","::1"):raise AssertionError("network")
        return orig(s,addr)
    with TemporaryDirectory() as tmp,patch.object(socket.socket,"connect",local):
        path=Path(tmp)
        b=Bank(path/"fixture.sqlite")
        adapter=Rate()
        orig_sleep=time.sleep
        sleeps=[]
        def wait(t):
            if t>=60:sleeps.append(t)
            else:orig_sleep(t)
        with patch.object(time,"sleep",wait):
            try:unit(b,adapter,path)
            except Blocked as exc:check(str(exc)=="http rejection","threshold")
            else:raise AssertionError()
        with b.tx() as d:
            b.state(d,165,"closed")
            rows=b.rows(d)
            check(len(rows)==2 and all(safe(r) for r in rows) and adapter.spacing==60 and sleeps==[90],"cooldown")
        for i in (164,165):
            e=port.recording(path/f"ep{i}")
            check(e[-3]["objective_success"] is None and not any(x["event_type"]=='action_executed' for x in e),"censored")
        return dict(synthetic=True,censored=[164,165],rejection_cooldowns=sleeps,spacing=adapter.spacing,dispatched=0,closed=165)
if __name__=="__main__":save('RATE_TEST.json',exercise())
