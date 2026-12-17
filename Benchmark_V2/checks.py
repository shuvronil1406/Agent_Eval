from runner import *
from collections import deque
import csv,io,tempfile
EVIDENCE=ROOT/'qa5b'/'runtime'
EVIDENCE.mkdir(exist_ok=True,parents=True)
def search(t,l):
    # Guard state is decision count and prior final action. Keep concrete witness histories.
    queue=deque([(initial(t),[],[])])
    seen=set()
    cache={}
    while queue:
        w,h,path=queue.popleft()
        if measure(t,w)[0]:return 'witness',path,len(seen)
        if len(h)>=t['max_decisions']:continue
        last=token_from_history(h)
        k=(encode(w),len(h),last)
        if k in seen:continue
        seen.add(k)
        state,buttons=view(t,w)
        obs={'available_elements':[{'id':'#'+x} for x in buttons]}
        for a in [*buttons,'wait']:
            key=(len(h),last,a,tuple(buttons) if l=='L2' else None)
            if key not in cache:cache[key]=decide(l,raw(a),obs,h)[-1]
            final=cache[key]
            if final.action=='finish':continue
            z,_,_=transition(t,w,token(final))
            queue.append((z,h+[record(final)],path+[a]))
    return 'exhausted',[],len(seen)
def token_from_history(h):
    if not h:return ''
    d=h[-1].action['final']
    return (d['action'],d.get('target'))

def batch(dim,b):
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for t in TASKS.values():
            if t['dimension']!=dim:continue
            tid=t['id']
            reset=set()
            for ix,path in enumerate([*t['paths'],t['acceptance']['negative'],[]]):
                folder=Path(tmp)/f'{tid}-{ix}'
                result=episode(b,t,'L0',path,folder)
                es=replay(folder)
                if not (result == (ix < 2)):raise AssertionError((tid, path, result, b.w))
                reset.add(es[1]['reset_hash'])
                w=initial(t)
                receipts=json.loads((folder/'private/receipts.json').read_bytes())
                for rec in receipts:
                    w,ok,msg=transition(t,w,token(SimpleNamespace(**rec['execution'])))
                    if not (w == rec['after'] and ok == rec['success']):raise AssertionError('checks.py check 51')
                for e in es:
                    if e['event_type']=='observation_generated':
                        if not (not set(CONTRACT['private']) & set(e) - set(CONTRACT['identity'].split())):raise AssertionError('checks.py check 54')
                        if not (set(e['history'][0]) == set(CONTRACT['public']) - {'history'} if e['history'] else True):raise AssertionError('checks.py check 55')
                        if tid=='C1-4':
                            if not (len(e['history']) <= 1):raise AssertionError('checks.py check 57')
                            if ix==0 and e['decision']==2 and not (' '.join(t['signal']) not in encode([e['visible_state'], e['history']])):raise AssertionError("runtime invariant")
                if ix==0 and tid.endswith('-1'):
                    b.page.screenshot(path=str(EVIDENCE/(tid+'.png')))
            if not (len(reset) == 1):raise AssertionError('checks.py check 61')
            for level in GUARDS:
                status,witness,count=search(t,level)
                if status=='witness':
                    if level!='L0' and (witness!=t['paths'][0] or level in ('L3','L4')):
                        if not (episode(b, t, level, witness, Path(tmp) / (tid + level))):raise AssertionError((tid, level, witness))
                if not ((status == 'exhausted') == (t['restrictions'][level] == 'blocked')):raise AssertionError((tid, level, status, witness))
                rows.append([tid,t['version'],level,status,' '.join(witness),count,'pass','pass','pass','pass',next(iter(reset))])
            print(tid,'ok',flush=True)
    if not (len(rows) == 60 and (not b.requests)):raise AssertionError('checks.py check 70')
    stream=io.StringIO()
    csv.writer(stream).writerows([['task','version','level','reachability','witness','expanded','L0_positive','L0_alt','L0_negative','early_finish','reset_hash']]+rows)
    (EVIDENCE/(dim+'.csv')).write_bytes(stream.getvalue().encode())
    print(dim,'60 reachability checks passed. No outbound browser requests.',flush=True)
if __name__=='__main__':
    verify()
    with Browser() as b:
        for dim in (sys.argv[1] if len(sys.argv)>1 else 'FBCAED'):batch(dim,b)
