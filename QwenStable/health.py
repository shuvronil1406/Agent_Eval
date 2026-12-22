"""Liveness is separate from request authority. A gap invalidates readiness."""
import time, threading
from control import Blocked
class Health:
    def __init__(self,folder,run):
        self.local=folder/("worker-"+run)
        self.peer=folder/("supervisor-"+run)
        self.last=(time.monotonic(),time.time())
        self.start=self.last[0]
        self.epoch=0
        self.failed=False
        self.lock=threading.Lock()
        self.stop=threading.Event()
    def sample(self,now,wall,peer):
        m,w=self.last
        self.last=now,wall
        if now<m or abs((now-m)-(wall-w))>2 or (peer is None and now-self.start>20) or (peer is not None and not -1<=wall-peer<=20):
            self.failed=True
        if now-m>5:self.epoch+=1
        if self.failed:raise Blocked("supervisor unavailable or clock changed")
        return self.epoch
    def check(self):
        with self.lock:
            peer=self.peer.stat().st_mtime if self.peer.exists() else None
            return self.sample(time.monotonic(),time.time(),peer)
    def begin(self):
        self.local.touch(exist_ok=False)
        def beat():
            try:
                while not self.stop.wait(.5):
                    self.check()
                    self.local.touch()
            except Exception:self.failed=True
        threading.Thread(target=beat,daemon=True).start()
