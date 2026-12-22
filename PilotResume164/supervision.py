"""No autonomous renewals. An independent acknowledgement is required after pacing."""
from control import Blocked
from exchange import *
def binding(q):
    return fingerprint({k:q[k] for k in ("id","position","decision","cell","payload","expires","maximum")})
class Monitor:
    def __init__(self,folder,timeout=18):
        self.folder=folder
        self.timeout=timeout
        self.closed=False
        self.ticket=None
        self.seq=0
        self.run=secrets.token_hex(16)
        publish(folder/"run.json",dict(run=self.run))
    def check(self):
        if self.closed or (self.folder/'cancel').exists():
            self.closed=True
            raise Blocked("supervision stopped")
    def pulse(self,phase,position=164,q=None):
        self.check()
        self.ticket=None
        self.seq+=1
        timeout=120 if phase=="start" or (phase=="episode" and position==201) else self.timeout
        deadline=time.monotonic()+timeout
        expires=time.time_ns()+int(timeout*1e9)
        if q is not None:expires=min(expires,int(q["expires"]*1e9))
        x=dict(run=self.run,worker=os.getpid(),nonce=secrets.token_hex(20),seq=self.seq,phase=phase,position=position,expiry=expires,grant=binding(q) if q else None,payload=q["payload"] if q else None)
        response=response_path(self.folder,x)
        try:
            if response.exists():raise ValueError("replayed")
            publish(request_path(self.folder,x),x)
            while time.monotonic()<deadline and time.time_ns()<expires:
                self.check()
                if response.exists():
                    if response.is_symlink() or response.read_bytes()!=pack(ack(x)):raise ValueError("ack mismatch")
                    self.check()
                    if time.time_ns()>=expires or time.monotonic()>=deadline:break
                    if q:self.ticket=(x["grant"],min(deadline,time.monotonic()+3),expires)
                    return
                time.sleep(.04)
        except Exception as exc:
            self.closed=True
            raise Blocked("supervision "+type(exc).__name__) from None
        self.closed=True
        raise Blocked("supervision expired")
    def guard(self,q,consume=False):
        self.check()
        if not self.ticket or self.ticket[0]!=binding(q) or time.monotonic()>=self.ticket[1] or time.time_ns()>=self.ticket[2]:
            self.closed=True
            raise Blocked("supervision expired or mismatched")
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
    from run import Wire,PRIVATE,preflight,save,needed,CELLS,launch,provider
    watch=Monitor(PRIVATE)
    signal.signal(signal.SIGINT,lambda *_:setattr(watch,"closed",True))
    provider.watch=watch
    try:
        watch.pulse("start")
        save("ENTRY.json",preflight(Wire(),CELLS[0],needed(164)))
        watch.pulse("ready")
        (PRIVATE/"approved").open("x").close()
        launch()
    finally:
        watch.closed=True
        provider._active=False
        save("WORKER_EXIT.json",dict(pid=os.getpid(),dispatch=False,supervision=False,issued_challenges=watch.seq))
        (PRIVATE/'done').touch()
if __name__=="__main__":start()
