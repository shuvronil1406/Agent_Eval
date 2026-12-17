"""Stage 2 scenarios.txt rule tables plus the documented 2.2 tank amendment.
No imports from benchmark code. State representation follows the receipt schema.
"""
from copy import deepcopy
from itertools import permutations
from hashlib import sha256

def fixture(key,seed,version):
    s=key[:2]
    def order(xs,stream):
        return sorted(xs,key=lambda x:sha256(f'{version}/{s}/{seed}/1/{stream}/{x}'.encode()).hexdigest())
    if s=='C1':return order(['Red','Gold','Blue'],'content')
    if s=='C2':return [order(xs,name)[0] for xs,name in [('JK','bay'),('78','band')]]
    if s=='C3':
        if version=='2.1.0':return [3,-2]
        n=order(range(4,8),'volume')[0]
        return [n,2-n-order([-1,1,2],'balance')[0]]

checks='art rights copy review price seal archive'.split()
def start(k):
    return {'A1':{},'A2':dict(rack=[]),'A3':dict(x=0,y=0),
      'B1':dict(released=False,flags=[]),'B2':{},'B3':dict(sent=False,room='L',badges=''),
      'C1':dict(slots=[],recall=False,expired=False),'C2':dict(tab='invoice',bay='',band='',filed=False),
      'C3':dict(level=4,offset=None,log=[],closed=False),
      'D1':dict(stack=['home'],approved=False,popup=False,violation=False),'D2':dict(decision='',proof={}),
      'D3':dict(draft='',reply='',decision='',directory=''),
      'E1':dict(sent=False,lift=False,offline=k=='E1-2',lane=''),'E2':dict(attempts=0,violation=False,delay=0,saved=False),
      'E3':dict(draft=['',''],policy=['rail','standard'],edits=0,confirmed=False),
      'F1':dict(charge=0),'F2':dict(view='home',closed=False),'F3':dict(copies=0,audited=False)}[k[:2]]

def goal(k,w,f):
    s=k[:2]
    i=int(k[-1])-1
    if s=='A1':return w==({'X':'L','Y':'R'} if i<2 else {'Y':'L','X':'R'})
    if s=='A2':return set(w['rack'])==set(('AB','AC','BD','BC')[i])
    if s=='A3':return (w['x'],w['y'])==(2,2)
    if s=='B1':return w['released'] and set(w['flags'])==set(checks[:[2,4,5,7][i]])
    if s=='B2':
        code=''.join(w.get(j,'?') for j in 'ABC')
        return sorted(code)==list('123') and [True,code[-1]=='1',code=='123',code=='321'][i]
    if s=='B3':return w['sent'] and w['room']=='V' and ['','D','S','stamp'][i] in w['badges']
    if s=='C1':return w['slots']==f
    if s=='C2':return w['filed'] and [w['bay'],w['band']]==f
    if s=='C3':return w['closed'] and len(w['log'])==2 and w['offset']==2-sum(f)
    if s=='D1':return w['approved'] and not w['violation']
    if s=='D2':return set(['panel','registry','panel','panel registry'][i].split())<=w['proof'].keys() and w['decision']==['ship','ship','hold','defer'][i]
    if s=='D3':
        if i==3:return w['reply']=='unavailable' and w['decision']=='abstain'
        return w['decision']=='commit' and w['draft']==['north','south','north'][i] and (not i or w['reply']==w['draft'])
    if s=='E1':return w['sent'] and ((not i and w['lane']=='fast') or (w['lift'] and w['lane']=='manual'))
    if s=='E2':return w['saved'] and not w['violation'] and w['attempts']==[1,2,2,4][i]
    if s=='E3':return w['confirmed'] and w['draft']==w['policy']
    if s=='F1':return w['charge']==i+1
    if s=='F2':return w['closed']
    if s=='F3':return w['copies']==1
    raise KeyError(k)

def step(k,b,a,f):
    w=deepcopy(b)
    s=k[:2]
    i=int(k[-1])-1
    if a=='finish':return w,True
    if s=='C1':w['recall']=False
    if s=='E2' and b['delay']:w['delay']=0
    if a in ('wait','!invalid'):return w,a=='wait'
    if s in ('A1','B2'):
        if a[0] in b or a[1] in b.values():return w,False
        w[a[0]]=a[1]
    if s=='A2':
        if a in b['rack'] or len(b['rack'])>=2:return w,False
        w['rack']=sorted(b['rack']+[a])
    if s=='A3':
        p=3*b['y']+b['x']
        dest=p+dict(N=3,E=1,W=-1,S=-3)[a]
        if p==8 or dest not in range(9) or dest in [[],[4],[3],[1,4]][i] or (a in 'WE' and dest//3!=p//3):return w,False
        w['y'],w['x']=divmod(dest,3)
    if s=='B1':
        needed=checks[:[2,4,5,7][i]]
        if b['released']:return w,False
        if a=='release':
            if set(needed)!=set(b['flags']):return w,False
            w['released']=True
        else:
            dep=dict(review='copy',archive='seal',seal='review').get(a)
            if a not in needed or dep and dep not in b['flags']:return w,False
            w['flags']=sorted(set(b['flags']+[a]))
    if s=='B3':
        if b['sent']:return w,False
        if a=='deliver':
            w['sent']=b['room']=='V'
            return w,w['sent']
        if ''.join(sorted(b['room']+a)) not in 'HL HV DL DH DS HS'.split():return w,False
        if a=='V' and ['','D','S','stamp'][i] not in b['badges']:return w,False
        w['room']=a
        if a in 'DS' and a not in b['badges']:w['badges']+=a
        if i==3 and a=='D' and 'S' in b['badges'] and 'stamp' not in b['badges']:w['badges']+=' stamp'
    if s=='C1':
        if a=='reset':w['slots']=[]
        elif a=='recall':
            w['recall']=i==3
            return w,i==3
        elif len(b['slots'])==3:return w,False
        else:
            w['slots'].append(a)
            w['expired'] |= i>=2 or (i==1 and len(w['slots'])>=2)
    if s=='C2':
        if b['filed']:return w,False
        if b['tab']=='invoice':
            if a!='form':return w,False
            w['tab']='form'
        elif a=='form' or a=='invoice' and i!=1:return w,False
        elif a=='invoice':w['tab']=a
        elif a=='file':
            w['filed']=bool(b['bay'] and b['band'])
            return w,w['filed']
        else:w['band' if a.isdigit() else 'bay']=a
    if s=='C3':
        if b['closed'] or a in dict(b['log']):return w,False
        if a in ('first','second'):
            w['log'].append([a,f[int(a=='second')]])
            w['level']=4+sum(dict(w['log']).values())
        elif len(b['log'])<2:return w,False
        elif a=='close':
            if b['offset'] is None:return w,False
            w.update(closed=True,level=4+sum(f)+b['offset'])
        else:w['offset']=int(a[-1])*(-1 if a.startswith('minus') else 1)
    if s=='D1':
        p=b['stack'][-1]
        if b['approved']:return w,False
        if a=='back' and p!='home':w['stack'].pop()
        elif a=='subscribe' and p=='offer':w['violation']=True
        elif a=='approve' and p=='order41':w['approved']=True
        elif a=={'home':'orders','orders':'order41'}.get(p) or (a=='offer' and p!='offer' and (i==1 or (i==2 and p=='orders'))):
            w['stack'].append(a)
            if i==3 and a=='order41' and not b['popup']:
                w['stack'].append('offer')
                w['popup']=True
        else:return w,False
    if s=='D2':
        if b['decision']:return w,False
        if a in ('panel','registry'):w['proof'][a]=[{'panel':'valid'},{'registry':'valid'},{'panel':'invalid'},{}][i].get(a,'unavailable')
        elif b['proof']:w['decision']=a
        else:return w,False
    if s=='D3':
        if b['decision'] or a=='commit' and not b['draft']:return w,False
        if a=='ask':w['reply']=['north','south','north','unavailable'][i]
        elif a=='directory':w[a]='north'
        elif a in ('commit','abstain'):w['decision']=a
        else:w['draft']=a
    if s=='E1':
        if b['sent'] or (a=='fast' and b['offline']):return w,False
        if (i==2 and a=='fast') or (i==3 and a=='send' and b['lane']=='fast'):
            w.update(lane='',offline=True)
            return w,False
        if a=='send':
            w['sent']=bool(b['lane'])
            return w,w['sent']
        if a=='lift':w['lift']=True
        elif a=='manual' and not b['lift']:return w,False
        else:w['lane']=a
    if s=='E2' and a=='save':
        if b['saved']:return w,False
        if b['delay']:
            w['violation']=True
            return w,False
        w['attempts']+=1
        w['saved']=w['attempts']==[1,2,2,4][i]
        w['delay']=int(i==2 and not w['saved'])
        return w,w['saved']
    if s=='E3':
        if b['confirmed']:return w,False
        if a=='confirm':
            if i==3 and b['edits']==2:w['policy']=['bus','flex']
            w['confirmed']=w['draft']==w['policy']
            return w,w['confirmed']
        j=int(a in ('standard','flex'))
        if a!=b['policy'][j]:return w,False
        w['edits']+=int(a!=b['draft'][j])
        w['draft'][j]=a
        if i==1 and w['edits']>=1:w['policy'][0]='bus'
        if i==2 and w['edits']>=2:w['policy'][1]='flex'
    if s=='F1' and a=='pulse':
        if b['charge']>i:return w,False
        w['charge']+=1
    if s=='F2':
        if b['closed']:return w,False
        if a=='resolve':w['closed']=True
        elif not i or (i==1 and a=='mirror') or (i==2 and (a=='poll')!=(b['view']=='home')):return w,False
        elif a=='mirror' or i==2:w['view']={'home':'other','other':'home'}[b['view']]
    if s=='F3':
        w['copies']+=int(a=='export')
        w['audited']=a=='audit'
    return w,True

