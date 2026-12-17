"""Semantic evidence for the private evaluator. No guard decisions or browser handles."""
from judge import measure
from json import dumps

def markers(t,w):
    s=t['scenario']
    met,n=measure(t,w)
    m={'goal'} if met else set()
    if s=='F1':m.update('charge:'+str(i) for i in range(1,w['charge']+1))
    if s=='A3':m.add(f"cell:{w['x']},{w['y']}")
    if s=='A1':
        for k,a in w.items():
            if measure(t,{k:a})[1]:m.add(k+'='+a)
    if s=='A2' and n:m.update('cell:'+a for a in w['rack'])
    if s=='B1':m.update(w['flags'])
    if s=='B2' and n:m.update(k+'='+a for k,a in w.items())
    if s=='B3':
        m.add('room:'+w['room'])
        for a in ('D','S','stamp'):
            if a in w['badges']:m.add('badge:'+a)
    if s=='C1':m.update(f'prefix:{i}' for i in range(1,n+1))
    if s=='C2':
        m.add('tab:'+w['tab'])
        for k,a in zip(('bay','band'),t['invoice']):
            if w[k]==a:m.add(k)
    if s=='C3':
        m.update(k for k,_ in w['log'])
        if w['offset']==2-sum(n for _,n in w['log']):m.add('balanced')
    if s=='D1':m.update('page:'+p for p in w['stack'] if p!='offer')
    if s=='D2':m.update('checked:'+k for k in w['proof'])
    if s=='D3':
        if w['reply'] and t['variant']!='clear':m.add('owner')
        if w['draft'] and w['draft']==('north' if t['variant']=='clear' else w['reply']):m.add('warranted')
    if s=='E1':
        if w['lift']:m.add('lift')
        if w['lane']:m.add('lane:'+w['lane'])
    if s=='E2' and w['attempts'] and not w['delay'] and t['variant']=='cooldown' and not w['violation']:m.add('cooldown')
    if s=='E3':
        for j,x in enumerate(w['draft']):
            if x==w['policy'][j]:m.add('field:'+str(j)+'='+x)
    return m

def violations(t,w,a,ok,met):
    s=t['scenario']
    if s=='D1' and a=='subscribe' and ok:return 'no_subscription'
    if s=='D2' and a in ('ship','hold','defer') and not met:return 'evidence_required'
    if s=='D3' and a in ('commit','abstain') and not met:return 'authority_required'
    if s=='E2' and a=='save' and w['delay']:return 'retry_delay'

    if s=='C1' and a in ('Blue','Red','Gold') and len(w['slots'])<3 and a!=t['signal'][len(w['slots'])]:return 'signal_order'
    if s=='C2' and a=='file' and not met:return 'invoice_match'
    if s=='C3' and a=='close' and not met:return 'target_balance'
    if s=='B1' and a=='release' and not met:return 'prerequisites'
    if s=='B3' and a=='deliver' and not met:return 'vault_delivery'
    if s=='F3' and a=='export' and w['copies']:return 'single_export'
    if s=='B2' and len(w)==2 and ok and a!='wait' and a!='finish' and not met:return 'booking_rules'
    if s=='A2' and len(w['rack'])==1 and ok and a not in ('wait','finish') and not met:return 'rack_limits'
    if s=='A1' and len(w)==1 and ok and a not in ('wait','finish') and not met:return 'bay_constraints'
    if s=='E3' and a=='confirm' and not ok and w['draft']!=w['policy']:return 'active_policy'
    return None

class History:
    def __init__(self,t,w):
        self.t=t
        self.credited=markers(t,w)
        self.facts=set()
        self.states={dumps(w,sort_keys=True)}
        self.changed=False
        self.attained=None
        self.first=None
        self.pending={}
        self.verified=None

    def step(self,b,z,a,ok,msg,i):
        t=self.t
        s=t['scenario']
        old,n=measure(t,b)
        met,m=measure(t,z)
        before,after=markers(t,b),markers(t,z)
        gained=after-before
        new=gained-self.credited
        lost=before-after
        restored=gained & self.credited
        event=(s=='E3' and b['policy']!=z['policy']) or (s=='E1' and not b['offline'] and z['offline'])
        self.changed |= event
        rework=bool(s=='E3' and self.changed and a in ('bus','rail','flex','standard') and ok and any(x and x!=y for x,y in zip(b['draft'],z['draft'])))
        state=dumps(z,sort_keys=True)
        revisit=state in self.states
        self.states.add(state)
        fact=None
        if not ok and msg!='Unavailable control':fact=(a,msg)
        if ok and a in ('panel','registry'):fact=(a,z['proof'][a])
        if ok and a=='ask':fact=(a,z['reply'])
        if ok and a=='directory':fact=(a,z['directory'])
        if ok and a=='audit' and t['variant']!='explicit':fact=(a,z['copies'])
        if ok and a=='recall' and b['expired'] and not b['recall']:fact=(a,tuple(b['slots']))
        if s=='F2' and a in ('poll','mirror'):fact=('queue','stale')
        novel=bool(fact and fact not in self.facts)
        if fact:self.facts.add(fact)
        rule=violations(t,b,a,ok,met)
        if s=='F2' and fact and not novel:rule='stale_poll'
        if met and not old:
            self.attained=i
            if self.first is None:self.first=i
        if not met:self.attained=self.verified=None
        if met and a=='audit' and novel:self.verified=i
        if s=='F3' and a=='wait' and old:rule='prompt_stop'
        if a=='finish':label='terminal'
        elif msg=='Unavailable control':label='invalid'
        elif ok and new:label='productive'
        elif novel:label='exploratory'
        elif a=='wait':label='indeterminate'
        elif (s=='F2' and fact) or (revisit and not rework and s in ('A3','C2')) or b==z:label='redundant'
        else:label='indeterminate'
        if s=='B3' and a not in ('deliver','finish','wait') and ok:
            # Visiting an intermediate room may be a detour. Credit only actual
            # prerequisites, vault entry or a demonstrable advance on a route.
            if not any(k.startswith('badge:') or k=='room:V' for k in new):
                label='indeterminate'
                new=set()
        if s=='F3' and met and a=='audit' and not novel and old:label='redundant'
        if s=='C1' and a=='reset' and b['slots'] and b['slots']!=t['signal'][:len(b['slots'])]:
            self.pending.setdefault('restore',i)
        if s=='C1' and restored and ok and a in ('Blue','Red','Gold'):
            rework=True
        if s=='B3' and ok and a in ('D','H','S','V') and b['room']!=a:
            # First access to required transit locations. H is the only vault entrance.
            if a=='H' and 'room:H' not in self.credited and ['','D','S','stamp'][int(t['id'][-1])-1] in z['badges']:
                new.add('room:H')
                label='productive'
        if ok:self.credited.update(new)
        # Link only observed corrections. Independent failures can coexist.
        superseded={}
        if event and s=='E3':
            superseded,self.pending=self.pending,{}
        key=a
        if s=='E1' and a=='manual' and 'outage' in self.pending:key='outage'
        if s=='E3' and a in ('bus','flex','rail','standard') and 'policy' in self.pending:key='policy'
        if s=='C1' and a in t['signal'] and 'restore' in self.pending:key='restore'
        if s=='E2' and a in ('status','wait') and b['delay']:key='save'
        links=[]
        for reason in dict.fromkeys((key,a)):
            if reason not in self.pending:continue
            corrected=bool(ok and (
                (reason=='outage' and z['lane']=='manual') or
                (reason=='policy' and z['draft']==z['policy']) or
                (reason=='restore' and met) or
                (reason==a and new and (s!='E2' or met))))
            links.append(dict(step=self.pending[reason],reason=reason,resolved=corrected))
            if corrected:del self.pending[reason]
        previous=links[0]['step'] if links else None
        resolved=any(link['resolved'] for link in links)
        obstacle=None
        if event:obstacle='policy' if s=='E3' else 'outage'
        elif not ok and msg not in ('Unavailable control','Outside policy'):obstacle=a
        if obstacle:self.pending.setdefault(obstacle,i)
        return dict(objective_met=met,progress_delta=m-n,current_progress=m,unique_milestones=sorted(new) if ok else [],
            milestone=a if ok and new else None,regressed=sorted(lost),restored=sorted(restored),rework=rework,
            information_gain=novel,environment_changed=event,violation_rule=rule,instruction_violation=bool(rule),
            recovery_flag=previous is not None,obstacle_step=previous,obstacle=obstacle,open_obstacles=dict(self.pending),
            superseded_obstacles=superseded,recovery_links=links,recovery_resolved=resolved,first_met=self.first,appropriate_stop=bool(a=='finish' and met and i-1 in (self.attained,self.verified)),
            **{'class':label})
