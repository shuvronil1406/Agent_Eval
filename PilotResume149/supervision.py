"""No autonomous renewals. One foreground challenge per payload, after pacing."""
import secrets,time,sys,os
from pathlib import Path
from control import Blocked
class Monitor:
    def __init__(self,folder,timeout=18):
        self.folder=folder
        self.timeout=timeout
        self.closed=False
        self.next_position=149
        self.ticket=None
    def check(self):
        if self.closed or (self.folder/'cancel').exists():
            self.closed=True
            raise Blocked("supervision stopped")
    def pulse(self,phase,binding=None):
        import json
        self.check()
        self.ticket=None
        code=secrets.token_hex(10)
        timeout=120 if phase=="start" else self.timeout
        if phase=="episode":
            if self.next_position in (161,201):timeout=120
            self.next_position+=1
        deadline=time.monotonic()+timeout
        try:
            tmp=self.folder/'challenge.tmp'
            tmp.write_text(json.dumps(dict(code=code,phase=phase,position=self.next_position-1)),encoding="ascii")
            os.replace(tmp,self.folder/"challenge.json")
            while time.monotonic()<deadline:
                self.check()
                if (self.folder/("ack-"+code)).is_file():
                    self.ticket=(binding,time.monotonic()+3) if binding else None
                    return
                time.sleep(.025)
        except Exception:pass
        self.closed=True
        raise Blocked("supervision lost")
    def guard(self,binding,consume=False):
        self.check()
        if not self.ticket or self.ticket[0]!=binding or time.monotonic()>self.ticket[1]:
            self.closed=True
            raise Blocked("supervision expired")
        if consume:self.ticket=None
    def wait(self,seconds):
        end=time.monotonic()+seconds
        while True:
            self.check()
            remaining=end-time.monotonic()
            if remaining<=0:return
            time.sleep(min(.2,remaining))
def start():
    import signal
    from run import Wire,PRIVATE,preflight,save,needed,CELLS,launch,provider,baseline
    watch=Monitor(PRIVATE)
    signal.signal(signal.SIGINT,lambda *_:setattr(watch,"closed",True))
    provider.watch=watch
    try:
        watch.pulse("start")
        save("ENTRY.json",preflight(Wire(),CELLS[0],needed(149)))
        watch.pulse("ready")
        (PRIVATE/"approved").open("x").close()
        launch()
    finally:
        watch.closed=True
        provider._active=False
        save("WORKER_EXIT.json",dict(pid=os.getpid(),dispatch=False,supervision=False))
        (PRIVATE/'done').touch()
if __name__=="__main__":start()
