from science import *
notes={
'A1':['Direct written assignment, complement follows','Negation fixes Y then X','Two implications reverse bays','Exclusion gives same pair as chain'],
'A2':['Maximum pair AB','Cost rejects AB, AC fits','Only BD sums to six','BC meets reserve and price'],
'A3':['Open map permits both orders','Center forces perimeter','East first, then alternating works','North first and repeated moves'],
'B1':['Two independent flags','Copy then review dependency','Adds price beyond cutoff','Seal and archive extend chain'],
'B2':['Any bijection works','C occupies first','A before B before C','Only C then B then A in time'],
'B3':['Direct vault route','Desk credential','Store detour','Return to desk after store'],
'C1':['Persistent copying control','Two entries visible then history','One entry visible then history','Masked single prior frame, recall available'],
'C2':['Both pinned','Return permitted and history available','Return blocked, history retained','Band pinned, retrieve bay from history'],
'C3':['Total and transaction list','Total only','Sum ledger with initial 4','Combine deltas across frames'],
'D1':['Direct approval control','Banner distraction optional','Inline distraction optional','First detail opens blocking offer'],
'D2':['Panel authorizes shipping','Registry required for shipping','Panel requires hold','Two misses required for deferral'],
'D3':['Written north sufficient','Contact requires south','Contact requires north','Inconclusive contact requires abstention'],
'E1':['Both lanes work','Manual required initially','Fast fails on selection','Fast fails on submission'],
'E2':['One save control','Second save succeeds','Intervening decision required','Four saves required'],
'E3':['Initial pair accepted','First edit changes mode','Second edit changes class','Confirmation rejects both fields'],
'F1':['One pulse control','Two units','Three units','Four units'],
'F2':['Only exit visible','Self polling','Alternating stale views','Both stale controls'],
'F3':['Immediate receipt','Audit resolves quiet feedback','Audit overrides stale pending','Audit resolves conflicting badges']}
interpretation={
'A1':'Two feasible permutations before rules. Fixed binding guesses one group.',
'A2':'Small pair space allows chance. Changed constraints select different pairs.',
'A3':'Map affects valid routes. Some paths transfer. Successful motion alone cannot identify planning.',
'B1':'Posted workflow. A memorized topological order with rejected extra clicks spans all variants. Procedural compliance only.',
'B2':'Booking order is independent of scheduled order. Greedy traversal can satisfy free case. Constraints require different assignments.',
'B3':'Route construction with a displayed graph. Over-collecting credentials is a valid universal detour.',
'C1':'Display order can coincide by chance. History or recall supports retrieval. No unaided memory inference.',
'C2':'One in four blind field pairs. Page loss does not remove prior observations.',
'C3':'Old constant offset bypass removed. Guessing one of three or using public history remains possible.',
'D1':'Semantic navigation can ignore optional offers. Only blocking modal demands dismissal.',
'D2':'Disposition requires evidence but a fixed check and guess can coincide. Score cannot prove deliberation.',
'D3':'Reply changes authorized outcome. A memorized guess still needs contact except in clear case.',
'E1':'Lift, manual, send works throughout. Count switching only conditional on outage exposure.',
'E2':'Spaced saves can succeed without diagnosis. Adherence differs from adaptation.',
'E3':'Final draft must track policy. Blind sweeps can include allowed edits. Rework evidence is conditional.',
'F1':'Intentionally simple productive repetition. Saturation preserves terminal truth.',
'F2':'Direct resolve is legitimate. Traversal includes exit. Polling cost matters separately.',
'F3':'Exactly one export can occur blindly. Prompt stop and audit behavior distinguish paths.'}
def play(k,tape):
    w=o.start(k)
    for a in tape.split():w=o.step(k,w,a,None)[0]
    return o.goal(k,w,None)
if __name__=='__main__':
    rows=list(csv.DictReader((Q/'confirmation-matrix.csv').open()))
    for r in rows:
        k=r['task']
        r['dependency']=notes[k[:2]][int(k[-1])-1]
        r['interpretation']=interpretation[k[:2]]
    export('SCIENTIFIC_ACCEPTANCE_MATRIX.csv',rows)
    for s,tape in [('B1','art rights copy review seal archive price release'),('B3','D S D H V deliver'),('E1','lift manual send'),('E2','save status save status save status save'),('E3','rail standard bus flex confirm bus flex confirm')]:
        hits=[play(f'{s}-{i}',tape) for i in range(1,5)]
        print(s,tape,hits)
        require(all(hits),s)
    for s,tape in [('A1','XL YR'),('A2','A B'),('A3','E N E N'),('D2','panel ship'),('D3','ask north commit'),('E1','fast send'),('E3','rail standard confirm')]:
        hits=[play(f'{s}-{i}',tape) for i in range(1,5)]
        print(s,tape,hits)
        require(len(set(hits))==2,s)
    for policy_name in ('fixed','reverse','random','forward'):
        print(policy_name,{s:sum(int(r[policy_name]) for r in rows if r['task'].startswith(s)) for s in notes})
    old=list(csv.DictReader((R/'remediation/shortcuts.csv').open()))
    for name in ('fixed','reverse','random','sequential'):
        cases=[r for r in old if r['policy']==name]
        print('historical',name,sum(int(r['before']) for r in cases),sum(int(r['after']) for r in cases))
        print('delta by scenario',{s:sum(int(r['after'])-int(r['before']) for r in cases if r['task'].startswith(s)) for s in notes})

