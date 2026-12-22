"""Stage 6A loopback-only companion to the checkpoint dashboard."""
import sys
import json
import threading
import os
import time
from uuid import uuid4
from urllib.parse import urlsplit,parse_qs
from transport import Credential,HOME,registry,Blocked,require
from gateway import Gateway,simulation,mock_profile,experiment
from pipeline import episode,mock_wire,recording
import runner
import dashboard

LOCAL=HOME/"local"


class Panel:
    def __init__(self,configured,folder=LOCAL,db=None):
        self.configured=configured is True
        self.folder=folder
        self.db=db
        self.models=registry()
        self.current=None
        self.status="idle"
        self.lock=threading.RLock()
        self.events=[]
        self.ledger=None
        self.plan=None
        self.budget={}

    def archives(self):
        return {p.parent.name:p.parent for p in self.folder.glob("*/seal")}

    def state(self):
        with self.lock:
            return dict(configured=self.configured,authentication="unverified",status=self.status,current=self.current,events=self.events[:],
                        archives=sorted(self.archives()),budget=self.budget,
                        authority="Stage 6A · $0.00 paid authority · mock provider only")

    def emit(self,e):
        with self.lock:
            self.events.append(e)
            if e["event_type"] in ("usage_recorded","checkpoint_created"):
                self.budget=self.ledger.snapshot()

    def control(self):
        while self.status=="paused":
            time.sleep(.05)
        if self.status=="stopping":
            return "stop"

    def work(self,config,task,level,experiment_id,parent):
        try:
            ledger=simulation(experiment_id,test_db=self.db)
            self.ledger=ledger
            self.budget=ledger.snapshot()
            require(not self.budget["blocked"] and not float(self.budget["pending_usd"]),"billing_hold")
            # Public action tape for transport diagnostics only, never a reference path.
            tape=[runner.raw("pulse"),runner.raw("pulse"),runner.raw("finish")]
            gw=Gateway(config,ledger,mock_wire(config,tape),Credential())
            dest=self.folder/self.current
            if parent:
                runner.publish(self.folder/(self.current+".parent"),parent)
            with runner.Browser() as browser:
                result=episode(browser,runner.TASKS[task],level,gw,dest,self.emit,self.control)
                require(not browser.requests,"browser_network")
            recording(dest)
            self.status="interrupted" if result is None else "complete"
        except Exception:
            self.status="blocked — inspect local integrity or pending exposure"

    def command(self,q):
        with self.lock:
            cmd=q["cmd"]
            if self.status in ("running","paused","stopping"):
                allowed={("running","pause"):"paused",("paused","resume"):"running",
                         ("running","stop"):"stopping",("paused","stop"):"stopping"}
                self.status=allowed[(self.status,cmd)]
                return
            parent=None
            if cmd=="resume":
                parent=q["attempt"]
                e=recording(self.archives()[parent])
                require(e[-1]["event_type"]=="run_interrupted","completed")
                h=e[0]
                cfg=mock_profile(self.models[h["config_id"]])
                require(h["config_hash"]==cfg["hash"],"changed_config")
                plan=(cfg,h["task_id"],h["condition"],h["experiment_id"])
            else:
                require(cmd=="start" and q["mode"]=="mock","offline_only")
                cfg=mock_profile(self.models[q["model"]])
                require(q["reasoning"]==cfg["reasoning"] and q["provider"]==cfg["provider"],"route")
                require(q["task"] in runner.TASKS and q["level"] in runner.GUARDS,"selection")
                plan=(cfg,q["task"],q["level"],uuid4().hex)
            self.events=[]
            self.current=uuid4().hex
            self.status="running"
            self.budget={}
            threading.Thread(target=self.work,args=(*plan,parent),daemon=False).start()


def server(secret,port=8766,folder=LOCAL,db=None):
    panel=Panel(secret.present,folder,db)
    service=dashboard.server(port,experiment.RESULTS if db is None else db.parent)
    original=service.RequestHandlerClass
    class Handler(original):
        def do_GET(self):
            if not self.allowed():return self.send_error(403)
            u=urlsplit(self.path)
            try:
                if u.path=="/":
                    page=(HOME/"panel.html").read_text(encoding="utf8")
                    return self.reply(page.replace("@SESSION@",service.app.token),"text/html")
                if u.path=="/scripted":
                    self.path="/"
                    return super().do_GET()
                if u.path=="/profiles":
                    return self.reply(dict(models=[dict(id=k,model=v["model"],reason=v["reasoning"],
                        provider="fixture") for k,v in panel.models.items()],tasks=list(runner.TASKS)))
                if u.path=="/provider-state":
                    return self.reply(panel.state())
                if u.path=="/recording":
                    return self.reply(recording(panel.archives()[parse_qs(u.query)["attempt"][0]]))
                return super().do_GET()
            except Exception:
                self.send_error(409,"Recording unavailable")

        def do_POST(self):
            if self.path!="/provider-control":return super().do_POST()
            if (not self.allowed() or self.headers.get("Origin")!="http://"+self.headers["Host"]
                    or self.headers.get("X-Session")!=service.app.token):return self.send_error(403)
            try:
                n=int(self.headers.get("Content-Length",0))
                require(0<n<4096,"size")
                panel.command(json.loads(self.rfile.read(n)))
                self.reply({"ok":True})
            except Exception:
                self.send_error(400,"Unavailable selection or operation")
    service.RequestHandlerClass=Handler
    service.panel=panel
    return service


if __name__=="__main__":
    secret=Credential(HOME/".env")
    if sys.argv[1:]==["check"]:
        print("Credential present and syntactically usable" if secret.present else "Credential absent or invalid. Offline mode available.")
    elif sys.argv[1:]==["serve"]:
        srv=server(secret)
        del secret
        print("Simulated transport only http://127.0.0.1:8766",flush=True)
        srv.serve_forever()
    else:
        print("Use check or serve")

