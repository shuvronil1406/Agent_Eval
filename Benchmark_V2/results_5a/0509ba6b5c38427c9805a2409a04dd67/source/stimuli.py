"""Versioned realization of the frozen 2.0.0 design. Private to the runner."""
from copy import deepcopy
from hashlib import sha256

VERSION='2.1.0'
def rank(scenario,seed,trial,stream,value):
    return sha256(f'{VERSION}/{scenario}/{seed}/{trial}/{stream}/{value}'.encode()).digest()

def realize(base,seed=None,trial=1):
    t=deepcopy(base)
    s=t['scenario']
    seed=t['seed'] if seed is None else seed
    def order(xs,stream):
        return sorted(xs,key=lambda a:rank(s,seed,trial,stream,a))
    t.update(seed=seed,trial=trial,version=VERSION,layout=order(t['actions'][:-2],'layout'))
    remap={}
    if s=='C1':
        colors=['Blue','Red','Gold']
        signal=order(colors,'content')
        t['signal']=signal
        remap=dict(zip(colors,signal))
        t['initial']='Display signal '+' '.join(signal)+'. Blank three-slot buffer.'
    if s=='C2':
        bay=order(['K','J'],'bay')
        band=order(['7','8'],'band')
        remap=dict(zip(['K','J','7','8'],bay+band))
        t['invoice']=[bay[0],band[0]]
        t['initial']=f"Invoice shows bay {bay[0]} and band {band[0]}. Empty dispatch form on another tab."
        t['predicate']=f"Filed {bay[0]} and {band[0]}"
    if remap:
        def convert(xs):return [remap.get(a,a) for a in xs]
        t['paths']=[convert(x) for x in t['paths']]
        t['acceptance'].update(positive=t['paths'],negative=convert(t['acceptance']['negative']))
    return t
