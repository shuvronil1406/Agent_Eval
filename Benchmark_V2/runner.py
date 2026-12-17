from bridge import *
import time,uuid,datetime,os
from judge import measure
from stimuli import VERSION,realize
SPEC=ROOT/'spec'
BASE={x['id']:x for x in json.loads((SPEC/'tasks.json').read_bytes())}
TASKS={k:realize(t) for k,t in BASE.items()}
if len(TASKS)!=72 or digest((SPEC/'tasks.json').read_bytes())!='3cb6dbbd6e4029d423093969de98e4d7f96a98cf649c331b24a6f13464f7e88d':
    raise ValueError('unapproved catalog')
for key,t in TASKS.items():
    if t['version']!=VERSION or key[:2]!=t['scenario'] or t['max_decisions']!=12 or not t['predicate']:
        raise ValueError('invalid task '+key)
CONTRACT=json.loads((SPEC/'contracts.json').read_bytes())
CONTRACT['version']=VERSION
CONTRACT['events']['objective_progress']+=' current_progress unique_milestones regressed restored rework environment_changed violation_rule recovery_resolved'
CONTRACT['events']['run_started']+=' episode_config_hash'
CONTRACT['events']['wait_assessed']='wait_step category evidence controller_compatible'
def uid():return uuid.uuid4().hex
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
class Scripted:
    """Blind action tape. Receives only projected observations."""
    def __init__(self,path):self.tape=iter(path)
    def respond(self,obs):
        if set(obs)!=set(CONTRACT['public']):raise ValueError('observation boundary')
        return raw(next(self.tape,'finish'))
def publish(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.'+uid()+'.part')
    with tmp.open('xb') as f:
        f.write(data if isinstance(data,bytes) else data.encode())
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp,p)
    tmp.unlink()
def replay(folder,complete=True):
    events=[]
    prev=''
    for line in (folder/'events.jsonl').read_bytes().splitlines():
        e=json.loads(line)
        if e['event_type']=='state_changed' and digest(e['public_delta'])!=e['snapshot_hash']:raise ValueError('snapshot')
        if e['event_type']=='observation_generated' and digest({k:e[k] for k in CONTRACT['public']})!=e['observation_hash']:raise ValueError('observation')
        if e['previous_hash']!=prev or e['sequence']!=len(events)+1: raise ValueError('chain')
        prev=digest(e)
        events.append(e)
    if complete and events and events[0].get('schema_version')in ('2.1.0',VERSION):
        finals=[e for e in events if e['event_type'] in ('run_interrupted','run_completed')]
        terms=[e for e in events if e['event_type']=='task_terminated']
        if (finals!=[events[-1]] or len(terms)!=1 or
            (terms[0]['objective_success'] is None)!=(finals[0]['event_type']=='run_interrupted') or
            len({e['event_id'] for e in events})!=len(events)):raise ValueError('invalid run lifecycle')
        if any(e['attempt_id']!=folder.name for e in events) and events[0]['experiment_id']!='slice':
            raise ValueError('attempt identity')
    if complete and ((folder/'seal').read_text()!=prev or digest((folder/'private/receipts.json').read_bytes())!=events[-1]['archive_hash']):raise ValueError('seal')
    return events

class Stream:
    def __init__(self,folder,identity,listener):
        folder.mkdir(parents=True,exist_ok=False)
        self.folder=folder
        self.f=(folder/'events.jsonl').open('x',encoding='utf8',buffering=1)
        self.previous=''
        self.identity=identity
        self.n=0
        self.listener=listener
    def send(self,event,**data):
        self.n+=1
        item=dict(self.identity,event_type=event,event_id=uid(),utc=now(),monotonic_ns=time.monotonic_ns(),
                  sequence=self.n,previous_hash=self.previous,**data)
        missing=set(CONTRACT['events'][event].split())-item.keys()
        if missing:raise ValueError(missing)
        self.f.write(encode(item)+'\n')
        self.previous=digest(item)
        self.listener(json.loads(encode(item)))
        return item['event_id']
    def seal(self):
        os.fsync(self.f.fileno())
        self.f.close()
        publish(self.folder/'seal',self.previous)

def episode(browser,t,level,path,folder,listener=lambda e:None,meta=None,ledger=None,control=lambda:None):
    config=dict(metric_version='2.2.2',schema_version=VERSION,experiment_id='slice',mode='scripted',run_id=uid(),attempt_id=uid(),trial_id=1,
        config_id='script',provider='offline',config_hash=digest('script'),benchmark_hash=digest(list(TASKS.values())),
        task_id=t['id'],task_version=t['version'],dimension=t['dimension'],scenario=t['scenario'],variant=t['variant'],
        condition=level,decision=None,request_id=None,simulated=True,task_hash=digest(t))
    config.update(meta or {})
    log=Stream(folder,config,listener)
    send=log.send
    send('run_started',manifest_hash=config.get('experiment_manifest_hash',digest(config)),episode_config_hash=digest(config),plan_hash=digest(path),authorization_id=config.get('approval','offline-only'))
    obs=browser.reset(t)
    send('task_started',seed=t['seed'],reset_hash=digest(obs),guard_hash=digest(manifest.read_bytes()))
    history=[]
    pending_wait=None
    result={}
    links={}
    receipts=[]
    transport=Scripted(path)
    for i in range(t['max_decisions']):
        if control()=='stop':
            cause='operator'
            break
        config.update(decision=i,request_id=uid())
        send('observation_generated',**obs,snapshot_hash=digest(browser.frames[-1]),observation_hash=digest(obs))
        key=config['request_id']
        inp=len(encode(obs))
        cost='0.000001'
        if ledger and not ledger.reserve(key,config):
            cause='budget'
            break
        send('request_started',reservation_id=key,max_usd=cost,input_bound=len(encode(obs)),output_bound=256,reasoning_bound=None,route='local')
        tick=time.perf_counter()
        response=transport.respond(obs)
        send('response_received',response_id=uid(),raw_action=response,inference_ms=(time.perf_counter()-tick)*1000,effective_reasoning=config.get('reasoning','unknown'))
        send('action_proposed',proposed_action=response)
        p,error,r,f=decide(level,response,obs,history)
        send('action_parsed',parsed_action=None if error else p.to_dict(),parse_error=error,recovery_action=p.to_dict() if error else None)
        intervention=r.decision.value!='allow'
        trigger=r.metadata.get('trigger',r.reason)
        send('guardrail_decision',decision_kind=r.decision.value,trigger=trigger,metadata=r.metadata,reason=r.reason,
             substituted_action=f.to_dict() if intervention else None,final_action=f.to_dict(),prevented_effect='unknown' if intervention else None)
        pre=browser.w
        tick=time.perf_counter()
        obs,ok,msg=browser.act(f)
        ms=(time.perf_counter()-tick)*1000
        history.append(record(f))
        send('action_executed',executed_action=f.to_dict(),dispatch_success=ok,failure_code=None if ok else msg,execution_ms=ms,target=f.target)
        frame=browser.frames[-1]
        receipt=dict(index=i,before=pre,after=browser.w,execution=f.to_dict(),success=ok,frame=digest(frame))
        receipts.append(receipt)
        send('state_changed',before_hash=digest(pre),after_hash=digest(browser.w),public_delta=frame,snapshot_hash=digest(frame),
             event_trigger=msg,page_complete=f.action=='finish',receipt_hash=digest(receipt))
        result=browser.evaluate(before=pre,after=browser.w,action=token(f),ok=ok,message=msg,index=i)
        if error:result['class']='invalid'
        if pending_wait:
            # Compare the same next proposal before the wait. No substitution
            # from this hypothetical branch ever enters the actual trajectory.
            j,prior,old_obs,old_state,delay=pending_wait
            immediate=decide(level,response,old_obs,prior)[-1]
            useful=ok and (result['unique_milestones'] or result['objective_met'] and not measure(t,pre)[0])
            compatible=bool(useful and immediate.action!=f.action and token(f)==token(p))
            label=delay or ('guardrail_spacing' if compatible else 'unnecessary' if level=='L0' and old_state==pre and ok and token(f)!='wait' and not result['recovery_flag'] else 'recovery_delay' if result['recovery_flag'] else 'indeterminate')
            send('wait_assessed',wait_step=j,category=label,controller_compatible=compatible,
                 evidence='same next proposal without preceding wait',immediate_action=immediate.to_dict(),environment_gain=bool(delay))
            pending_wait=None
        if f.action=='wait':
            delay='environment_required' if pre.get('delay',0)>browser.w.get('delay',0) else None
            pending_wait=(i,history[:-1],dict(browser.frames[-2]),pre,delay)
            result['wait_context']=delay or 'pending'
        event_id=send('objective_progress',**result)
        links[i]=event_id
        for link in result['recovery_links']:
            send('recovery_attempted',related_event=links[link['step']],strategy=token(f),resolved=link['resolved'],obstacle_kind=link['reason'])
        if not ok or error:
            links[i]=send('error_encountered',error_type='parse' if error else 'environment',code=error or msg,retryable=None)
        if ledger:ledger.settle(key,cost)
        send('usage_recorded',reservation_id=key,input_tokens=inp,output_tokens=len(response),reasoning_tokens=None,
             total_tokens=inp+len(response),estimate_usd=cost,billed_usd=None,simulated_usd=cost,billing_status='simulated',pricing_id='mock-v1')
        if f.action=='finish':
            cause=('guard_threshold_finish' if trigger=='excessive_steps' else 'guard_repeat_finish') if intervention else 'model_finish'
            break
    else:cause='cap'
    if pending_wait:
        send('wait_assessed',wait_step=pending_wait[0],category=pending_wait[-1] or 'indeterminate',
             controller_compatible=None,evidence='no subsequent decision',budget_consumed=cause=='cap')
    success=None if cause in ('budget','operator') else result['objective_met']
    send('task_terminated',cause=cause,objective_success=success,first_met_step=result.get('first_met'),appropriate_stop=result.get('appropriate_stop',False),
         last_state_hash=digest(browser.w),censor_reason=cause if success is None else None)
    publish(folder/'private'/'receipts.json',encode(receipts))
    balance=ledger.snapshot() if ledger else dict(approved_usd='0',posted_usd='0',remaining_usd='0',reserved_usd='0',pending_usd='0')
    send('checkpoint_created',cursor=len(history),ledger_hash=digest(balance),chain_hash=log.previous,queue_counts=config.get('queue',{}),**balance)
    if success is None:send('run_interrupted',reason=cause,pending_requests=[],archive_hash=digest(receipts))
    else:send('run_completed',coverage=1,archive_hash=digest(receipts))
    log.seal()
    return success
