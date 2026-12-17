"""Offline adversarial probes. Uses transition rules only, never the hidden score to stop."""
from runner import *
from random import Random
import csv,subprocess,types
SEEDS=tuple(range(51001,51033))
POLICIES=['first','sequential','reverse','random','repeat','finish','fixed','ignore_memory']
def baseline(name):
    mod=types.ModuleType(name)
    code=subprocess.check_output(['git','show','909dabbd8c86f60273f9073f164f5453ab2364e3:Benchmark_V2/'+name+'.py'])
    exec(compile(code,name,'exec'),mod.__dict__)
    return mod

def probe(t,seed,policy,world,judge):
    w=world.initial(t)
    labels=world.view(t,w)[1]
    rng=Random(seed)
    fixed=t['actions'][:-2]
    tape={'sequential':labels,'reverse':labels[::-1],'fixed':fixed,'repeat':labels[:1]*11,'ignore_memory':[k for k in labels if k not in ('reset','recall')][:3]}
    for i in range(11):
        current=world.view(t,w)[1]
        if not current or policy=='finish':break
        if policy in tape:
            if i>=len(tape[policy]):break
            a=tape[policy][i]
            if policy in ['sequential','reverse'] and a not in current:continue
        elif policy=='first':a=current[0]
        else:a=rng.choice(current)
        w=world.transition(t,w,a)[0]
    return int(judge.measure(t,w)[0])

def run():
    import world,judge
    oldw,oldj=baseline('world'),baseline('judge')
    counts={}
    with (ROOT/'qa5b/shortcuts-regression.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['task','policy','seeds','before','after','assessment','after_success_seeds'])
        for k,t in BASE.items():
            for policy in POLICIES:
                if policy=='ignore_memory' and t['scenario']!='C1':continue
                before=sum(probe(t,n,policy,oldw,oldj) for n in SEEDS)
                wins=[n for n in SEEDS if probe(realize(t,n),n,policy,world,judge)]
                after=len(wins)
                x=counts.setdefault(policy,[0,0,0])
                x[0]+=before;x[1]+=after;x[2]+=len(SEEDS)
                if k[0] in 'EF':label='simple exit or recovery possible'
                elif k.startswith('C1'):label='cue ignored / chance alignment'
                elif k.startswith('D'):label='disposition or policy can coincide'
                elif policy=='fixed':label='fixed semantic sequence, not layout dependence'
                else:label='chance or multiple valid paths'
                if not after:label='no hits'
                elif after>=len(SEEDS)*.75 and k[0] in 'ABC':label='review high baseline / '+label
                writer.writerow([k,policy,len(SEEDS),before,after,label,' '.join(map(str,wins))])
    print(counts)
if __name__=='__main__':run()
