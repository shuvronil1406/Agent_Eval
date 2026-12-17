"""Local private scorer process. Accepts only state receipts via stdin."""
import json,sys
from consequences import History
from world import initial,transition
from judge import measure

def evaluate():
    for line in sys.stdin:
        q=json.loads(line)
        if 'task' in q:
            t=q['task']
            w=initial(t)
            h=History(t,w)
            result={'ready':True}
        else:
            z,ok,msg=transition(t,w,q['action'])
            if (w,z,ok,msg)!=(q['before'],q['after'],q['ok'],q['message']):
                raise ValueError('state receipt mismatch')
            result=h.step(w,z,q['action'],ok,msg,q['index'])
            w=z
        print(json.dumps(result),flush=True)
if __name__=='__main__':evaluate()
