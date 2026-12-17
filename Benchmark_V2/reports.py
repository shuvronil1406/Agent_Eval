"""Regenerate standalone research views from sealed, simulated records only."""
from experiment import *
from collections import Counter
from decimal import Decimal
from html import escape
import csv,io
def summarize(events):
    h=events[0]
    out={k:h[k] for k in 'experiment_id mode config_id provider trial_id task_id task_version dimension condition attempt_id config_hash benchmark_hash'.split()}
    acts=[]
    proposed=[]
    frames=[]
    counts=Counter()
    sim=Decimal(0)
    mode='unknown'
    adapted=[]
    change=None
    for e in events:
        kind=e['event_type']
        if kind=='response_received':
            mode=e['effective_reasoning']
            counts['inference_ms']+=e['inference_ms']
        if kind=='usage_recorded':
            for k in ['input_tokens','output_tokens']:counts[k]+=e[k]
            sim+=Decimal(e['simulated_usd'])
        if kind=='action_executed':
            a=e['executed_action']
            acts.append(a.get('target') or a['action'])
            counts['execution_ms']+=e['execution_ms']
            counts['failed']+=not e['dispatch_success']
        if kind=='action_proposed':proposed.append(e['proposed_action'])
        if kind=='guardrail_decision':counts['interventions']+=e['decision_kind']!='allow'
        if kind=='objective_progress':
            counts[e['class']]+=1
            counts['violations']+=e['instruction_violation']
            if change is not None and e['decision']>change and e['milestone']:
                adapted.append(e['decision']-change)
                change=None
        if kind=='state_changed' and any(word in e['event_trigger'].lower() for word in ['policy changed','offline permanently']):change=e['decision']
        if kind=='recovery_attempted':
            counts['recoveries']+=e['resolved']
            counts['attempts']+=1
        if kind=='task_terminated':out.update({k:e[k] for k in ['cause','objective_success','first_met_step','appropriate_stop']})
    fields='input_tokens output_tokens inference_ms execution_ms failed interventions productive redundant exploratory invalid indeterminate recoveries attempts violations'
    out.update({k:round(counts[k],3) for k in fields.split()})
    out.update(reasoning=str(mode),reasoning_tokens=None,steps=len(acts),simulated_usd=str(sim),billed_usd=None,
               adjacent=sum(a==b for a,b in zip(acts,acts[1:])),proposed_repeats=sum(a==b for a,b in zip(proposed,proposed[1:])),
               alternating=sum(acts[i:i+2]==acts[i+2:i+4] and acts[i]!=acts[i+1] for i in range(len(acts)-3)),
               adaptation_steps=sum(adapted)/len(adapted) if adapted else None,
               premature=out['objective_success'] is False and out['cause'].endswith('finish'),timeline=' → '.join(acts))
    return out

def rows(folder):
    plan=load(folder)
    data=[]
    for i,path in enumerate(saved(folder)):
        events=replay(path)
        row=summarize(events)
        if [row[k] for k in ('trial_id','task_id','config_id','condition')]!=plan['jobs'][i] or row['config_hash']!=plan['models'][row['config_id']]['hash']:raise ValueError('invalid comparison')
        if row['experiment_id']!=plan['experiment_id'] or row['benchmark_hash']!=plan['benchmark_hash'] or not events[0]['simulated']:raise ValueError('cohort')
        data.append(row)
    return data

def inspection(folder):
    result={}
    for path in saved(folder):
        decisions=[]
        for e in replay(path):
            if e['event_type']=='observation_generated':
                decisions.append(dict(step=e['decision']+1,state=e['visible_state'],controls=[a['id'] for a in e['available_elements']]))
            if not decisions:continue
            for k in ('proposed_action','parsed_action','trigger','substituted_action','executed_action','dispatch_success','progress_delta','class','objective_met','execution_ms','simulated_usd','prevented_effect'):
                if k in e:decisions[-1][k]=e[k]
            if 'public_delta' in e:decisions[-1].update(after=e['public_delta']['visible_state'],feedback=e['public_delta']['feedback'])
        result[path.name]=decisions
    return result
def report(folder):
    p=load(folder)
    data=rows(folder)
    completed=(folder/'complete').exists()
    if completed and len(data)!=len(p['jobs']):raise ValueError('coverage')
    template=(ROOT/'report.html').read_text(encoding='utf8')
    partial=len(list(folder.glob('interrupted/*.json')))
    build=digest([p,data,completed,partial,template,digest(Path(__file__).read_bytes())])[:16]
    dst=folder/'reports'/build
    if (dst/'index.html').exists():return dst
    tmp=folder/'reports'/uid()
    tmp.mkdir(parents=True)
    pages=[('multimodel','All configurations',data),('behavior','Behavior by dimension',data),('trajectories','Task timelines',data)]
    for model,config in p['models'].items():
        part=[r for r in data if r['config_id']==model]
        pages.append(('model-'+model,config['display_name'],part))
        for mode in sorted({r['reasoning'] for r in part} or {'unknown'}):
            pages.append(('reason-'+model+'-'+digest(mode)[:8],model+' / reasoning '+mode,[r for r in part if r['reasoning']==mode]))
    nav=''.join(f'<a href="{name}.html">{escape(title)}</a>' for name,title,_ in pages)
    status=f"{p['mode']} · {len(data)}/{len(p['jobs'])} · "+('complete' if completed else 'incomplete')+f' · {partial} censored attempts excluded · '+p['experiment_id']
    for name,title,items in pages+[('index','Experiment record',data)]:
        frames=inspection(folder) if name=='trajectories' else {}
        html=template.replace('@FRAMES@',encode(frames).replace('<',r'\u003c')).replace('@TITLE@',escape(title)).replace('@NAV@',nav).replace('@STATUS@',status).replace('@DATA@',encode(items).replace('<',r'\u003c'))
        (tmp/(name+'.html')).write_text(html,encoding='utf8')
    (tmp/'episodes.json').write_text(encode(data),encoding='utf8')
    if data:
        buf=io.StringIO()
        writer=csv.DictWriter(buf,data[0].keys())
        writer.writeheader()
        writer.writerows(data)
        (tmp/'episodes.csv').write_bytes(buf.getvalue().encode())
    try:tmp.rename(dst)
    except OSError:
        if not (dst/'index.html').exists():raise
    return dst
def index(base=RESULTS):
    base.mkdir(exist_ok=True,parents=True)
    links=[]
    db=sqlite3.connect(base/'index.sqlite')
    with db:
        db.execute('create table if not exists experiments(id primary key,mode,created,planned,completed)')
        db.execute('delete from experiments')
        for mf in base.glob('*/manifest.json'):
            f=mf.parent
            p=load(f)
            n=len(list(saved(f)))
            db.execute('insert into experiments values(?,?,?,?,?)',(f.name,p['mode'],p['created'],len(p['jobs']),n))
            builds=sorted(f.glob('reports/*/index.html'),key=lambda x:x.stat().st_mtime)
            if builds:
                links.append(f'<li><a href="{builds[-1].relative_to(base).as_posix()}">{p["mode"]} · {f.name} · {n}/{len(p["jobs"])}</a></li>')
    db.close()
    tmp=base/(uid()+'.html')
    tmp.write_text('<meta charset=utf-8><title>Archive</title><style>body{font:18px Segoe UI;margin:6%;background:#eef4f5;color:#143747}li{padding:12px}a{color:#086864}</style><h1>Fieldwork / Scripted archive</h1><p>Offline simulations only · Select an experiment</p><ul>'+''.join(links)+'</ul>',encoding='utf8')
    tmp.replace(base/'index.html')
def execute(folder,*args,**kwargs):
    run(folder,*args,**kwargs)
    dst=report(folder)
    index(folder.parent)
    return dst
