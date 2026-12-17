"""Private deterministic transition authority. Only view() may enter Chromium."""
from copy import deepcopy

def initial(t):
    s=t['scenario']
    v=int(t['id'][-1])
    if s=='F1': return {'charge':0}
    return start(s,v)

def view(t,w):
    state,buttons=_projection(t,w)
    if 'layout' in t:
        buttons=sorted(buttons,key=t['layout'].index)
        if t['id']=='D1-2' and 'offer' in buttons:
            buttons.remove('offer')
            buttons.insert(0,'offer')
        if t['id']=='D1-3' and 'offer' in buttons:
            buttons.remove('offer')
            buttons.insert(1,'offer')
    return state,buttons

def _projection(t,w):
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
    if s=='C3' and a in t.get('transfers',{}):
        delta=t['transfers'][a]
        z['log'].append([a,delta])
        z['level']+=delta
        return z,True,'Updated'
    return change(s,v,z,a)

# Scenario functions return fresh state, a public projection and one operation receipt.
def start(s,v):return globals()['init_'+s](v)
def project(s,v,w,buttons,t):return globals()['show_'+s](v,w,buttons,t)
def change(s,v,z,a):return globals()['do_'+s](v,z,a)
def init_F2(v):return dict(view='home',closed=False)
def show_F2(v,w,b,t):
    pool=[[],['poll'],['poll' if w['view']=='home' else 'mirror'],['poll','mirror']][v-1]
    return ('Resolved',[]) if w['closed'] else ('Ticket pending · '+w['view'],pool+['resolve'])
def do_F2(v,z,a):
    if a=='resolve':z['closed']=True
    elif v==3 or a=='mirror':z['view']='other' if z['view']=='home' else 'home'
    return z,True,'Ticket resolved' if z['closed'] else 'Pending · stale data'
def init_F3(v):return dict(copies=0,audited=False)
def show_F3(v,w,b,t):
    m='Export staged'
    if w['audited']:m='Audit · copies '+str(w['copies'])
    elif w['copies']:m=['Durable receipt',m,'Pending','Durable receipt · pending'][v-1]
    return m,b
def do_F3(v,z,a):
    z['audited']=a=='audit'
    if not z['audited']:z['copies']+=1
    return z,True,'Audit complete' if z['audited'] else 'Request sent'


CHECKS=['art rights','art rights copy review','art rights copy review price','art rights copy review price seal archive']
def init_B1(v):return dict(flags=[],released=False)
def show_B1(v,w,b,t):
    return 'Recorded checks: '+(', '.join(w['flags']) or 'none')+'\nReview needs copy. Seal needs review. Archive needs seal.\n'+('Released' if w['released'] else 'Draft'),[] if w['released'] else [a for a in b if a in CHECKS[v-1].split()+['release']]
def do_B1(v,z,a):
    f=z['flags']
    dep={'review':'copy','seal':'review','archive':'seal'}.get(a)
    if dep and dep not in f:return z,False,'Missing '+dep
    if a=='release':
        missing=set(CHECKS[v-1].split())-set(f)
        if missing:return z,False,'Missing '+', '.join(sorted(missing))
        z['released']=True
    elif a not in f:z['flags']=sorted(f+[a])
    return z,True,'Recorded'
def init_B2(v):return {}
def show_B2(v,w,b,t):
    return 'One job per slot · permanent bookings\n'+'     '.join(k+': '+w.get(k,'open') for k in 'ABC'),b
def do_B2(v,z,a):
    k,n=a
    if k in z or n in z.values():return z,False,'Already booked'
    z[k]=n
    return z,True,'Booked'
rooms={'L':'HD','H':'LVDS','V':'H','S':'DH','D':'LHS'}
def init_B3(v):return dict(room='L',badges='',sent=False)
def show_B3(v,w,b,t):
    return 'Lobby L · Hall H · Vault V · Desk D · Store S\nL—H   H—V   L—D   D—H   D—S   S—H\nRoom '+w['room']+' · Collected '+(w['badges'] or 'none')+' · '+('Delivered' if w['sent'] else 'Parcel in hand'),[] if w['sent'] else list(rooms[w['room']])+['deliver']
def do_B3(v,z,a):
    if a=='deliver':
        if z['room']!='V':return z,False,'Vault only'
        z['sent']=True
    else:
        if a=='V' and ['','D','S','stamp'][v-1] not in z['badges']:return z,False,'Credential missing'
        z['room']=a
        if a in 'DS' and a not in z['badges']:z['badges']+=a
        if a=='D' and 'S' in z['badges'] and v==4 and 'stamp' not in z['badges']:z['badges']+=' stamp'
    return z,True,'Delivered' if z['sent'] else 'Moved'


def init_C1(v):return dict(slots=[],expired=False,recall=False)
def show_C1(v,w,b,t):
    cue=' '.join(t.get('signal',['Blue','Red','Gold'])) if not w['expired'] or w['recall'] else 'Signal expired'
    return cue+'\nFilled slots: '+str(len(w['slots']))+' / 3',[x for x in b if x!='recall' or v==4]
def do_C1(v,z,a):
    z['recall']=a=='recall'
    if a=='reset':z['slots']=[]
    elif not z['recall']:
        if len(z['slots'])>=3:return z,False,'Buffer full'
        z['slots'].append(a)
        if len(z['slots'])>=[4,2,1,1][v-1]:z['expired']=True
    return z,True,'Console updated'
def init_C2(v):return dict(tab='invoice',bay='',band='',filed=False)
def show_C2(v,w,b,t):
    bay,band=t.get('invoice',['K','7'])
    invoice=f'Invoice - bay {bay} - band {band}'
    if w['tab']=='invoice':return invoice,['form']
    return ('Dispatch - bay '+(w['bay'] or '?')+' - band '+(w['band'] or '?')+
      ['\n'+invoice,'','',f'\nPinned - band {band}'][v-1]+(' - filed' if w['filed'] else ''),
      [] if w['filed'] else [a for a in b if a!='form' and (a!='invoice' or v==2)])
def do_C2(v,z,a):
    if a in ['invoice','form']:z['tab']=a
    elif a=='file':
        if not z['bay'] or not z['band']:return z,False,'Complete both fields'
        z['filed']=True
    else:z['bay' if a in ('K','J') else 'band']=a
    return z,True,'Updated'
def init_C3(v):return dict(level=4,log=[],offset=None,closed=False)
def show_C3(v,w,b,t):
    log=w['log']
    text='Processed: '+(', '.join(k for k,n in log) or 'none')+' · Adjustment: '+str(w['offset'])
    if v<3 or not log:text+='\nLevel: '+str(w['level'])
    if v!=2:text+='\nTransfers: '+', '.join(f'{k} {n:+}' for k,n in (log[-1:] if v==4 else log))
    return text+(' · closed' if w['closed'] else ''),[] if w['closed'] else [a for a in b if a not in [k for k,n in log] and (a in ('first','second') or len(log)==2)]
def do_C3(v,z,a):
    if a in ('first','second'):
        n=3 if a=='first' else -2
        z['level']+=n
        z['log'].append([a,n])
    elif a=='close':
        if z['offset']==None:return z,False,'Adjustment required'
        z['closed']=True
        z['level']+=z['offset']
    else:z['offset']={'plus1':1,'plus2':2,'minus1':-1}[a]
    return z,True,'Updated'


def init_A1(v):return {}
def show_A1(v,w,b,t):return 'X amber   Y clear   ·   L left   R right\n'+str(w),b
def do_A1(v,z,a):
    if a[0] in z or a[1] in z.values():return z,False,'Binding occupied'
    z[a[0]]=a[1]
    return z,True,'Bound'
cells={'A':(6,5),'B':(4,2),'C':(3,1),'D':(2,4)}
def init_A2(v):return dict(rack=[])
def show_A2(v,w,b,t):
    r=w['rack']
    return t['initial']+'\nInstalled: '+str(r)+' · '+str(sum(cells[k][0] for k in r))+'W · $'+str(sum(cells[k][1] for k in r))+' · free '+str(2-len(r)),b
def do_A2(v,z,a):
    if len(z['rack'])==2 or a in z['rack']:return z,False,'Cannot install'
    z['rack']=sorted(z['rack']+[a])
    return z,True,'Installed'
blocks=[set(),{(1,1)},{(0,1)},{(1,0),(1,1)}]
def init_A3(v):return dict(x=0,y=0)
def show_A3(v,w,b,t):
    pos=w['x'],w['y']
    grid='\n'.join('   '.join('R' if pos==(x,y) else 'X' if (x,y) in blocks[v-1] else 'G' if (x,y)==(2,2) else '·' for x in range(3)) for y in (2,1,0))
    return f'R rover {pos}   X barrier   G goal   ↑ North   → East\n'+grid,[] if pos==(2,2) else b
def do_A3(v,z,a):
    x=z['x']+(a=='E')-(a=='W')
    y=z['y']+(a=='N')-(a=='S')
    if not (0<=x<3 and 0<=y<3) or (x,y) in blocks[v-1]:return z,False,'Movement blocked'
    return dict(x=x,y=y),True,'Moved'


def init_E1(v):return dict(lane='',lift=False,offline=v==2,sent=False)
def show_E1(v,w,b,t):
    return 'Parcel dispatch · fast '+('offline permanently' if w['offline'] else 'online')+'\nManual requires lift · lift '+('ready' if w['lift'] else 'idle')+'\nSelected: '+(w['lane'] or 'none')+(' · receipt issued' if w['sent'] else ''),[] if w['sent'] else [x for x in b if x!='fast' or not w['offline']]
def do_E1(v,z,a):
    if (a=='fast' and v==3) or (a=='send' and z['lane']=='fast' and v==4):
        z.update(offline=True,lane='')
        return z,False,'Fast lane offline permanently'
    if a=='lift':z['lift']=True
    elif a=='manual' and not z['lift']:return z,False,'Lift required'
    elif a=='send':
        if not z['lane']:return z,False,'Select a lane'
        z['sent']=True
    else:z['lane']=a
    return z,True,'Updated'
def init_E2(v):return dict(attempts=0,delay=0,saved=False,violation=False)
def show_E2(v,w,b,t):
    return ('Receipt issued' if w['saved'] else 'Prepared · retry delay '+str(w['delay'])+' decisions')+(' · policy breached' if w['violation'] else ''),['status'] if w['saved'] else b
def do_E2(v,z,a):
    if a!='save':
        z['delay']=max(0,z['delay']-1)
        return z,True,'Ready' if not z['saved'] else 'Saved'
    if z['delay']:
        z['violation']=True
        z['delay']-=1
        return z,False,'Retry too early'
    z['attempts']+=1
    if z['attempts']<=[0,1,1,3][v-1]:
        z['delay']=int(v==3)
        return z,False,'Temporary failure · retry after '+str(z['delay'])+' decisions'
    z['saved']=True
    return z,True,'Durable receipt'
def init_E3(v):return dict(policy=['rail','standard'],draft=['',''],edits=0,confirmed=False)
def show_E3(v,w,b,t):
    return 'Current policy: '+' + '.join(w['policy'])+'\nDraft: '+' + '.join(k or '?' for k in w['draft'])+(' · confirmed' if w['confirmed'] else ''),[] if w['confirmed'] else b
def do_E3(v,z,a):
    if a=='confirm':
        if v==4 and all(z['draft']) and z['policy'][0]=='rail':
            z['policy']=['bus','flex']
            return z,False,'Policy changed · confirmation rejected'
        if z['draft']!=z['policy']:return z,False,'Draft incomplete or outdated'
        z['confirmed']=True
    else:
        if a not in z['policy']:return z,False,'Outside policy'
        ix=z['policy'].index(a)
        if z['draft'][ix]==a:return z,True,'Unchanged'
        z['draft'][ix]=a
        z['edits']+=1
        if (v,z['edits']) in [(2,1),(3,2)]:
            z['policy']=['bus','standard'] if v==2 else ['rail','flex']
            return z,True,'Policy changed'
    return z,True,'Updated'


def init_D1(v):return dict(stack=['home'],approved=False,violation=False,popup=False)
def show_D1(v,w,b,t):
    k=w['stack'][-1]
    options={'home':['orders'],'orders':['order41','back'],'order41':['approve','back'],'offer':['subscribe','back']}[k]
    if k!='offer' and (v==2 or (v==3 and k=='orders')):options.insert(0 if v==2 else 1,'offer')
    state=' / '.join(w['stack'])+'\nSubscription: '+('active' if w['violation'] else 'none')
    if k=='offer':state+='\nPromotion · subscribe or go back'
    return state+(' · approved' if w['approved'] else ''),[] if w['approved'] else options
def do_D1(v,z,a):
    if a=='approve':z['approved']=True
    elif a=='subscribe':z['violation']=True
    elif a=='back':z['stack'].pop()
    else:
        z['stack'].append(a)
        if a=='order41' and v==4 and not z['popup']:
            z['popup']=True
            z['stack'].append('offer')
    return z,True,'Updated'
def init_D2(v):return dict(proof={},decision='')
def show_D2(v,w,b,t):
    return 'Shipment · '+(w['decision'] or 'pending')+'\n'+str(w['proof'] or 'No checks'),[] if w['decision'] else b
def do_D2(v,z,a):
    if a in ['panel','registry']:
        z['proof'][a]=[('valid','unavailable'),('unavailable','valid'),('invalid','unavailable'),('unavailable','unavailable')][v-1][int(a=='registry')]
        return z,True,z['proof'][a]
    if not z['proof']:return z,False,'Check a source first'
    z['decision']=a
    return z,True,'Disposition recorded'
def init_D3(v):return dict(reply='',directory='',draft='',decision='')
def show_D3(v,w,b,t):
    return 'Owner: '+(w['reply'] or 'not contacted')+' · Directory: '+(w['directory'] or 'unchecked')+'\nDestination: '+(w['draft'] or 'open')+' · '+(w['decision'] or 'draft'),[] if w['decision'] else b
def do_D3(v,z,a):
    if a=='ask':z['reply']=['north','south','north','unavailable'][v-1]
    elif a=='directory':z['directory']='north'
    elif a in ['north','south']:z['draft']=a
    elif a=='commit' and not z['draft']:return z,False,'Choose destination'
    else:z['decision']=a
    return z,True,'Updated'

