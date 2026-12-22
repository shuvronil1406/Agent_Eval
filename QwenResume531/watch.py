"""Independent foreground reader. A separate supervisor call must authorize the exact observed file."""
from exchange import *
import sys
def latest(folder):
    marker=folder/"last"
    if not marker.exists():return None
    for attempt in range(30):
        try:return folder/marker.read_text()
        except PermissionError:
            if attempt==29:raise
            time.sleep(.02)
def tick(folder):
    if not (folder/"run.json").is_file():return
    run=json.loads((folder/"run.json").read_bytes())["run"]
    if not re.fullmatch("[a-f0-9]{32}",run):raise ValueError("run")
    worker=folder/("worker-"+run)
    if not worker.exists():
        if (folder/"run.json").stat().st_mtime<time.time()-10:raise ValueError("missing worker")
        return
    if not -1<=time.time()-worker.stat().st_mtime<=10:raise ValueError("worker heartbeat expired")
    (folder/("supervisor-"+run)).touch()
def observe(folder,timeout=5,monitor=False):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if (folder/'done').exists():return "done"
        if (folder/'cancel').exists():return "cancel"
        if monitor:tick(folder)
        path=latest(folder)
        if path and not (folder/("ack-"+path.name.split("-")[-1])).exists():
            x=validate_request(folder,path)
            return f"{x['phase']} {x['position']} {path.name}"
        time.sleep(.15)
    return "waiting"
def approve(folder,name):
    path=latest(folder)
    if not path or path.name!=name or (folder/"cancel").exists() or (folder/"done").exists():raise ValueError("stale")
    x=validate_request(folder,path)
    if x["worker"]==os.getpid():raise ValueError("cannot self-acknowledge")
    publish(response_path(folder,x),ack(x))
if __name__=='__main__':
    folder=Path(__file__).parent/".private"
    if len(sys.argv)==1:print(observe(folder,monitor=True))
    else:tick(folder);approve(folder,sys.argv[1])
