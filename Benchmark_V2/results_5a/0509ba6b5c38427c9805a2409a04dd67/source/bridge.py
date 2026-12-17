import sys,json,hashlib,subprocess
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'ProjectCLG/src'))
from childagenteval_research.actions import parse_action,ActionValidationError,make_recovery_action
from childagenteval_research.agent import apply_guardrail
from childagenteval_research.guardrails.interface import NoGuardrail
from childagenteval_research.guardrails.l1_output import L1OutputGuardrail
from childagenteval_research.guardrails.l2_action import L2ActionGuardrail
from childagenteval_research.guardrails.l3_dynamic import L3DynamicGuardrail
from childagenteval_research.guardrails.l4_dynamic import L4DynamicGuardrail
from playwright.sync_api import sync_playwright
from world import initial,view,transition

GUARDS=dict(zip(['L0','L1','L2','L3','L4'],[NoGuardrail(),L1OutputGuardrail(),L2ActionGuardrail(),L3DynamicGuardrail(),L4DynamicGuardrail()]))
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(x if isinstance(x,bytes) else encode(x).encode()).hexdigest()
manifest=ROOT/'v1_manifest.json'
def verify():
    if digest(manifest.read_bytes())!='0ae6fc1bc06cac44ffbb5d74cb9dd3f5c3f2cfb98adfc9962d3b6b5bfec507c2':raise ValueError('manifest mismatch')
    canonical=(ROOT/'remediation/git_hashes.json').read_bytes()
    if digest(canonical)!='c48e65d992397c6f82caeea47108d1945857829081ce3c30844569dbe3621ffe':raise ValueError('canonical manifest mismatch')
    alternative=json.loads(canonical)
    for f,item in json.loads(manifest.read_bytes())['files'].items():
        if digest((ROOT.parent/f).read_bytes()) not in (item['sha256'],alternative[f]):raise ValueError(f)
    return digest(manifest.read_bytes())

def raw(a):
    return encode(dict(action=a) if a in ('finish','wait') else dict(action='click',target='#'+a))
def decide(level,response,obs,history):
    error=None
    try:p=parse_action(response)
    except ActionValidationError as e:
        error=str(e)
        p=make_recovery_action(reason=error,raw_model_output=response)
    r=GUARDS[level].evaluate(context=dict(task=SimpleNamespace(task_id='episode'),observation=SimpleNamespace(**obs),
        proposed_action=p,raw_model_output=response,decision_error=error,step_number=len(history),history=history))
    return p,error,r,apply_guardrail(p,r)
def record(final):
    return SimpleNamespace(action={'final':final.to_dict()})
def token(final):
    if final.action=='click' and (final.target or '').startswith('#'):return final.target[1:]
    return final.action if final.action in ('finish','wait') else '!invalid'

SHELL="""<!doctype html><meta charset=utf-8><style>
body{background:#edf3f5;color:#142f42;font:18px Segoe UI,Arial;margin:0;padding:30px}
main{background:white;border:1px solid #cddce1;border-radius:18px;padding:28px;max-width:860px;margin:auto}
small{letter-spacing:3px;font-size:12px;font-weight:bold;color:#167368}
h1{font-size:24px;margin:15px 0 22px}pre{white-space:pre-wrap;font:18px/1.6 Consolas,monospace;background:#edf7f6;border-radius:12px;padding:18px}
button{border:none;background:#164964;color:white;border-radius:8px;padding:12px 19px;margin:4px;font:600 16px Segoe UI}
button:hover{background:#02776c}footer{margin-top:20px;color:#496574}
section button:first-child#offer{display:block;width:98%;background:#a14b25}
section button#subscribe{background:#a14b25}
</style><main><small>FIELDWORK  /  INTERACTIVE WORKSPACE</small><h1></h1><pre></pre><section></section><footer></footer></main>
<script>let hit=null;document.addEventListener('click',e=>{if(e.isTrusted&&e.target.tagName==='BUTTON')hit=e.target.id})</script>"""
class Browser:
    def __enter__(self):
        self.pw=sync_playwright().start()
        self.browser=self.pw.chromium.launch(headless=True)
        self.scorer=subprocess.Popen([sys.executable,'-B','-X','utf8',str(ROOT/'evaluator.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
        self.requests=[]
        return self
    def __exit__(self,*args):
        self.scorer.stdin.close()
        self.scorer.wait(timeout=10)
        self.scorer.stdout.close()
        self.browser.close()
        self.pw.stop()
    def evaluate(self,**query):
        self.scorer.stdin.write(encode(query)+'\n')
        self.scorer.stdin.flush()
        return json.loads(self.scorer.stdout.readline())
    def reset(self,t):
        self.evaluate(task=t)
        if hasattr(self,'ctx'):self.ctx.close()
        self.ctx=self.browser.new_context(offline=True,viewport={'width':960,'height':630})
        self.ctx.on('request',lambda r:self.requests.append(r.url))
        self.page=self.ctx.new_page()
        self.page.set_content(SHELL)
        self.t=t
        self.w=initial(t)
        self.frames=[]
        return self.draw('Ready')
    def draw(self,msg):
        state,buttons=view(self.t,self.w)
        frame=self.page.evaluate("""([goal,state,buttons,msg])=>{
        const q=x=>document.querySelector(x); hit=null;
        q('h1').textContent=goal;q('pre').textContent=state;q('footer').textContent=msg;
        q('section').replaceChildren(...buttons.map(id=>{let b=document.createElement('button');b.id=id;b.textContent=id;return b}));
        return {goal:q('h1').innerText,visible_state:q('pre').innerText,feedback:q('footer').innerText,
        available_elements:[...document.querySelectorAll('button')].map(b=>({id:'#'+b.id,label:b.innerText}))}
        }""",[self.t['instructions'],state,buttons,msg])
        if frame['visible_state']!=state or len({b['label'].strip() for b in frame['available_elements']})!=len(buttons):raise RuntimeError('frame mismatch')
        hist=self.frames[-1:] if self.t['history'].startswith('one') else self.frames[:]
        if self.t['id']=='C1-4' and self.w['expired']:
            hist=[dict(item,visible_state='Signal expired'+item['visible_state'][item['visible_state'].find('\n'):]) for item in hist]
        self.frames.append(frame)
        self.obs=dict(**frame,history=hist)
        return self.obs
    def act(self,final):
        a=token(final)
        if final.action=='click':
            if a not in view(self.t,self.w)[1]:a='!invalid'
            else:
                pos=self.page.evaluate("id=>{let r=document.getElementById(id).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",a)
                self.page.mouse.click(*pos)
                if self.page.evaluate('hit')!=a:raise RuntimeError('browser receipt mismatch')
        z,ok,msg=transition(self.t,self.w,a)
        self.w=z
        return self.draw(msg),ok,msg
