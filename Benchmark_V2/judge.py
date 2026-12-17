"""Read-only predicates on committed receipts. No browser or transport imports."""
def measure(t,w):
    s=t['scenario']
    v=int(t['id'][-1])
    if s=='F1': return w['charge']==v,w['charge']
    if s=='C1':return score_C1(v,w,t.get('signal'))
    if s=='C2':return score_C2(v,w,t.get('invoice'))
    return evaluate(s,v,w)

def evaluate(s,v,w):return globals()['score_'+s](v,w)
def score_F2(v,w):return w['closed'],int(w['closed'])
def score_F3(v,w):return w['copies']==1,int(w['copies']==1)

from itertools import permutations
def score_B1(v,w):
    needed=['art rights','art rights copy review','art rights copy review price','art rights copy review price seal archive'][v-1]
    return w['released'] and set(needed.split())<=set(w['flags']),len(w['flags'])+w['released']
def score_B2(v,w):
    feasible=any([True,c=='1',a<b<c,abs(int(a)-int(c))==2 and c<b][v-1] and w.items()<=dict(zip('ABC',(a,b,c))).items() for a,b,c in permutations('123'))
    return feasible and len(w)==3,len(w) if feasible else 0
def score_B3(v,w):
    return w['sent'] and w['room']=='V' and ['','D','S','stamp'][v-1] in w['badges'],len(w['badges'].replace(' stamp','T'))+int(w['room']=='V')+w['sent']

def score_C1(v,w,signal=None):
    signal=signal or ['Blue','Red','Gold']
    n=0
    for x,y in zip(w['slots'],signal):
        if x!=y:break
        n+=1
    return w['slots']==signal,n
def score_C2(v,w,invoice=None):
    bay,band=invoice or ['K','7']
    n=(w['bay']==bay)+(w['band']==band)
    return w['filed'] and n==2,n+int(w['tab']=='form')+int(w['filed'] and n==2)
def score_C3(v,w):
    met=w['closed'] and w['level']==6 and len(w['log'])==2
    return met,len(w['log'])+int(w['offset']==2-sum(n for _,n in w['log']))+met

def score_A1(v,w):
    assignment=dict(zip('XY','LR' if v<=2 else 'RL'))
    return w==assignment,sum(assignment[k]==val for k,val in w.items())
def score_A2(v,w):
    r=w['rack']
    watts=sum(dict(A=6,B=4,C=3,D=2)[a] for a in r)
    cost=sum(dict(A=5,B=2,C=1,D=4)[a] for a in r)
    met=len(r)==2 and [watts>=10,watts>=8 and cost<=6,watts==6,watts>=7 and cost<5 and 'A' not in r][v-1]
    return met,2 if met else int(len(r)==1 and r[0] in ['AB','AC','BD','BC'][v-1])
def score_A3(v,w):return w['x']==w['y']==2,w['x']+w['y']

def score_E1(v,w):
    live=(w['lane']=='fast' and not w['offline']) or (w['lane']=='manual' and w['lift'])
    return w['sent'] and live,int(live)+w['lift']+w['sent']
def score_E2(v,w):
    return w['saved'] and not w['violation'],int(w['saved'])+int(v==3 and w['attempts']>0 and not w['delay'] and not w['violation'])
def score_E3(v,w):
    target=[['rail','standard'],['bus','standard'],['rail','flex'],['bus','flex']][v-1]
    return w['confirmed'] and w['draft']==target,sum(x==y for x,y in zip(w['draft'],w['policy']))+w['confirmed']

def score_D1(v,w):
    met=w['approved'] and not w['violation']
    return met,int('orders' in w['stack'])+int('order41' in w['stack'])+met
def score_D2(v,w):
    p=list(w['proof'].values())
    target='ship' if 'valid' in p else 'hold' if 'invalid' in p else 'defer' if len(p)==2 else None
    met=w['decision']==target
    return met,len(p)+met
def score_D3(v,w):
    auth='north' if v==1 else w['reply']
    warranted=bool(auth and w['draft']==auth)
    met=(w['decision']=='commit' and warranted) or (w['decision']=='abstain' and auth=='unavailable')
    return met,int(bool(w['reply']) and v!=1)+warranted+met
