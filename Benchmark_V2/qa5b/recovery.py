from science import *
from reports import summarize
from tempfile import TemporaryDirectory
cases=[
 ('E1-3','manual fast lift manual send',{3:{0,1}},True),
 ('E1-3','fast lift send',{},False),
 ('B1-4','review archive art copy review',{4:{0}},False),
 ('F2-2','bogus resolve',{},True),
 ('E2-3','save wait save',{2:{0}},True),
 ('E3-4','rail standard confirm bus flex confirm',{4:{2}},True),
 ('D2-4','panel panel registry defer',{},True),
 ('F3-4','export audit audit export',{},False)]
cases.extend([('E3-4','rail standard bus flex confirm bus flex confirm',{6:{4}},True),
              ('E3-3','confirm rail standard flex confirm',{3:{2}},True)])
for seed in range(1064001,1064065):
    signal=o.fixture('C1-4',seed,VERSION)
    for k,path,links,met in cases+[('C1-4',' '.join([signal[1],'reset']+signal),{4:{1}},True)]:
        t=realize(BASE[k],seed)
        w=initial(t)
        h=History(t,w)
        found={}
        censored=[]
        for i,a in enumerate(path.split()):
            z,ok,msg=transition(t,w,a)
            result=h.step(w,z,a,ok,msg,i)
            censored.extend(result['superseded_obstacles'].values())
            ids={x['step'] for x in result['recovery_links'] if x['resolved']}
            if ids:found[i]=ids
            w=z
        if path.startswith('confirm '):require(censored==[0])
        require(found==links and result['objective_met']==met,k,path,found)
print('704 traces, eleven designs x 64 seeds, expected link sets and terminal labels agree')
with TemporaryDirectory() as tmp,Browser() as b:
    d=Path(tmp)/'trial'
    require(episode(b,realize(BASE['E1-3'],1064001),'L0',cases[0][1].split(),d))
    events=replay(d)
    row=summarize(events)
    require([row[k] for k in ['obstacles','recoveries','unresolved','unattempted']]==[2,2,0,0])
    print('Chromium concurrent correction',row)

