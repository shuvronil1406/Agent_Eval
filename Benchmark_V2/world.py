"""Private deterministic transition authority. Only view() may enter Chromium."""
from copy import deepcopy

def initial(t):
    s=t['scenario']
    v=int(t['id'][-1])
    if s=='F1': return {'charge':0}
    return start(s,v)

def view(t,w):
    s=t['scenario']
    v=int(t['id'][-1])
    buttons=t['actions'][:-2]
    if s=='F1':
        return f"Charge  {w['charge']} / {v}", buttons if w['charge']<v else ['inspect']
    return project(s,v,w,buttons,t)

def transition(t,w,a):
    s=t['scenario']
    v=int(t['id'][-1])
    z=deepcopy(w)
    if a=='finish': return z,True,'Finished'
    if s=='C1':z['recall']=False
    if a=='wait' and s!='E2': return z,True,'Waited'
    if a not in view(t,w)[1] and a!='wait':
        if s=='E2':z['delay']=max(0,z['delay']-1)
        return z,False,'Unavailable control'
    if s=='F1':
        if a=='pulse': z['charge']+=1
        return z,True,'Meter updated' if a=='pulse' else 'Meter checked'
    return change(s,v,z,a)
