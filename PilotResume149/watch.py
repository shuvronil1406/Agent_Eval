"""Read only. The supervisor must respond separately to each fresh challenge."""
from pathlib import Path
import time,json,sys
def observe(folder,timeout=7):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if (folder/'done').exists():return "done"
        if (folder/'cancel').exists():return "cancel"
        path=folder/'challenge.json'
        if path.exists():
            x=json.loads(path.read_bytes())
            if not (folder/('ack-'+x['code'])).exists():
                return x['phase']+' '+str(x['position'])+' '+x['code']
        time.sleep(.1)
    return "waiting"
if __name__=='__main__':print(observe(Path(__file__).parent/(".private" if len(sys.argv)==1 else ".private/test")))
