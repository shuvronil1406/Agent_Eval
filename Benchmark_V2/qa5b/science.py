from baseline import *
import oracle as o
import csv,random,types
from collections import Counter,deque
from itertools import permutations
from world import view
from judge import measure

def require(ok,*detail):
    if not ok:raise AssertionError(detail)

def export(name,rows):
    with (Q/name).open('w',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def guard(t,l,path):
    w=initial(t)
    hist=[]
    for a in path+['finish']:
        obs=dict(available_elements=[dict(id='#'+x) for x in view(t,w)[1]])
        p,error,r,f=decide(l,raw(a),obs,hist)
        require(not error)
        if token(f)=='finish':break
        w=transition(t,w,token(f))[0]
        hist.append(record(f))
    return measure(t,w)[0]

def search(k,f,actions,level):
    # No state-changing invalid operation beyond the delay/expiry of a wait.
    todo=deque([(o.start(k),[])])
    seen=set()
    while todo:
        w,path=todo.popleft()
        if o.goal(k,w,f):return path,len(seen)
        if len(path)>=5:continue
        key=encode(w),tuple(path[-1:])
        if key in seen:continue
        seen.add(key)
        for a in actions+['wait']:
            if path[-1:]==[a]:
                if level=='L4':continue
                a='wait'
            z,ok=o.step(k,w,a,f)
            if ok or z!=w:todo.append((z,path+[a]))
    return None,len(seen)

def policy(t,f,name,n):
    k=t['id']
    w=initial(t)
    buttons=view(t,w)[1]
    tape={'fixed':t['actions'][:-2],'reverse':buttons[::-1],'forward':buttons}.get(name)
    rng=random.Random(n)
    for i in range(11):
        choices=view(t,w)[1]
        if not choices:break
        if tape is None:a=rng.choice(choices)
        elif i>=len(tape):break
        else:
            a=tape[i]
            if name!='fixed' and a not in choices:continue
        w=transition(t,w,a)[0]
    return int(o.goal(k,w,f))

def witnesses(spec,f,s):
    paths=[x.split() for x in spec[2:]]
    mapping={}
    if s=='C1':mapping=dict(zip('Blue Red Gold'.split(),f))
    if s=='C2':mapping=dict(zip('KJ78',[f[0],('J' if f[0]=='K' else 'K'),f[1],('8' if f[1]=='7' else '7')]))
    if s=='C3':
        right={1:'plus1',2:'plus2',-1:'minus1'}[2-sum(f)]
        mapping={'plus1':right,right:'plus1'}
    return [[mapping.get(a,a) for a in p] for p in paths]+[[]]

def test(panel):
    n0,ver={'discovery':(731001,'2.1.0'),'confirmation':(842001,VERSION)}[panel]
    lines=[l.split('|') for l in (R/'spec/scenarios.txt').read_text(encoding='utf8').splitlines() if l]
    counts=Counter()
    matrix=[]
    reach=[]
    distribution=Counter()
    for n in range(n0,n0+4096):
        t=realize(BASE['C1-4'],n,1,ver)
        order=tuple(x for x in view(t,initial(t))[1] if x in t['signal'])
        require(t['signal']==o.fixture('C1-4',n,ver))
        distribution[' '.join(order),' '.join(t['signal'])]+=1
    require(len(distribution)==36)
    export(panel+'-signal.csv',[dict(layout=a,signal=b,n=c) for (a,b),c in sorted(distribution.items())])
    for i in range(0,len(lines),5):
        s=lines[i][0]
        actions=lines[i][7].split()
        for j in range(1,5):
            k=f'{s}-{j}'
            row=dict(task=k,blind_memory=0,variant=lines[i+j][0],contrast=lines[i+j][1],seeds=64,fixed=0,reverse=0,random=0,forward=0)
            stimulus=set()
            for n in range(n0,n0+64):
                t=realize(BASE[k],n,1,ver)
                f=o.fixture(k,n,ver)
                stimulus.add(str(f))
                require(initial(t)==o.start(k),k,'reset')
                if panel=='confirmation':
                    repeat=realize(BASE[k],n,2)
                    require(dict(repeat,trial=1)==t,k,'trial')
                if s=='C3':row['blind_memory']+=int(sum(f)==1)
                if s=='C1':row['blind_memory']+=int([a for a in view(t,initial(t))[1] if a in f]==f)
                if s=='C2':row['blind_memory']+=int(f==['K','7'])
                for name in ('fixed','reverse','random','forward'):row[name]+=policy(t,f,name,n)
                paths=witnesses(lines[i+j],f,s)
                require(t['paths']==paths[:2] and t['acceptance']['negative']==paths[2],k)
                for idx,path in enumerate(paths):
                    w=o.start(k)
                    for a in path+['finish']:
                        z,ok=o.step(k,w,a,f)
                        actual=transition(t,w,a)[:2]
                        require(actual==(z,ok),k,w,a,actual,z,ok)
                        require(o.goal(k,z,f)==measure(t,z)[0],k,z)
                        w=z
                        counts['path_steps']+=1
                    require(o.goal(k,w,f)==(idx<2),k,w)
                    counts['terminal_fixtures']+=1
                if n>=n0+2:continue
                if n==n0:row['instance_sha256']=digest(t)
                # Explore the full reachable state graph within the decision cap.
                todo=deque([(o.start(k),0)])
                seen=set()
                while todo:
                    w,d=todo.popleft()
                    code=encode(w)
                    if code in seen:continue
                    seen.add(code)
                    expected=o.goal(k,w,f)
                    require(measure(t,w)[0]==expected,k,w)
                    counts['states']+=1
                    if d==12:continue
                    for a in actions+['wait','finish','!invalid']:
                        z,ok=o.step(k,w,a,f)
                        prod=transition(t,w,a)
                        require(prod[:2]==(z,ok),k,w,a,prod,z,ok)
                        if ok and a in actions:require(a in view(t,w)[1],k,w,a)
                        if a!='finish' and encode(z) not in seen:todo.append((z,d+1))
                        counts['edges']+=1
                # Mutate actual implementations at their output boundary.
                for a in paths[0]:
                    z,ok=o.step(k,o.start(k),a,f)
                    if z!=o.start(k):break
                require(z!=o.start(k),k)
                mutants=[(lambda: (initial(t),ok),(z,ok)),(lambda: not measure(t,initial(t))[0],False)]
                for fn,expected in mutants:
                    try:require(fn()==expected)
                    except AssertionError:counts['mutations_detected']+=1
                    else:raise AssertionError('survivor '+k)
                for level in GUARDS:
                    direct=guard(t,level,paths[0])
                    path,size=search(k,f,actions,level) if level in ('L3','L4') else (paths[0],0)
                    if path is not None:require(guard(t,level,path),k,path,level)
                    else:require(not direct)
                    status='exhausted' if path is None else 'direct' if direct else 'alternative'
                    reach.append(dict(task=k,seed=n,guard=level,status=status,witness=' '.join(path or []),expanded=size))
                    if n==n0:row[level]=status
            if s[0]!='C':row['blind_memory']=''
            row.update(stimuli=len(stimulus),oracle='pass',paths='two positive, negative, empty')
            matrix.append(row)
    require(len(matrix)==72 and len(reach)==720)
    export(panel+'-matrix.csv',matrix)
    export(panel+'-reach.csv',reach)
    print(panel,dict(counts),Counter(r['status'] for r in reach))
    print('blind', {name:sum(r[name] for r in matrix) for name in ('fixed','reverse','random','forward')})
    print('C1 display',sum(c for (a,b),c in distribution.items() if a==b),min(distribution.values()),max(distribution.values()))
    print('exhausted', [r['task'] for r in reach if r['status']=='exhausted' and r['seed']==n0 and r['guard']=='L4'])
    print('alternative',[r['task'] for r in reach if r['status']=='alternative' and r['seed']==n0 and r['guard']=='L4'])
if __name__=='__main__':test(sys.argv[1])

