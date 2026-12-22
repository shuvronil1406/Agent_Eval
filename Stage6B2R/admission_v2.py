"""6B.2.1 conservative admission, all money in nano-USD."""
import sys,json,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'.deps'),str(ROOT.parent/'Stage6B1'),str(ROOT.parent/'Stage6A')]
from authority import need,Hold,nano,digest
from tokenizers import Tokenizer,models,pre_tokenizers,trainers
from jinja2.sandbox import ImmutableSandboxedEnvironment
from decimal import Decimal
PLAN=json.loads((ROOT.parent/'Stage6B2/LIVE_REQUEST_PLAN.json').read_bytes())['requests']
ROUTE='chutes/fp8'
MODEL='qwen/qwen3.5-27b'
def encode(body):
    return json.dumps(body,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()

class Estimator:
    def __init__(self,fixture=False):
        self.fixture=fixture
        if fixture:
            self.tokenizer=Tokenizer(models.BPE())
            self.tokenizer.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False)
            self.tokenizer.train_from_iterator(['diagnostic fixture only'],trainers.BpeTrainer(
                vocab_size=270,initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),show_progress=False))
            template="{% for m in messages %}<|im_start|>{{m.role}}\n{{m.content}}<|im_end|>\n{% endfor %}<|im_start|>assistant\n{% if not enable_thinking %}<think>\n\n</think>\n\n{% endif %}"
            self.revision='test-only-byte-BPE'
        else:
            pin=ROOT/'assets.json'
            need(pin.exists())
            data=json.loads(pin.read_bytes())
            need(data['model']=='Qwen/Qwen3.5-27B')
            self.revision=data['revision']
            for name in ['tokenizer.json','chat_template.jinja']:
                need(sha((ROOT/'.assets'/name).read_bytes())==data['files'][name])
            self.tokenizer=Tokenizer.from_file(str(ROOT/'.assets/tokenizer.json'))
            template=(ROOT/'.assets/chat_template.jinja').read_text(encoding='utf8')
        self.template_hash=sha(template.encode())
        self.template=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True).from_string(template)
    def count(self,text):
        return len(self.tokenizer.encode(text,add_special_tokens=False).ids)
    def estimate(self,b):
        m=b['messages']
        raw=sum(self.count(x['content']) for x in m)
        variants=[self.count(self.template.render(messages=m,add_generation_prompt=True,enable_thinking=v)) for v in (False,True)]
        local=variants[int(b['reasoning']['effort']=='low')]
        # Cover the larger reasoning template and one extra complete framing layer.
        extra=max(variants)-local+max(0,max(variants)-raw)
        return dict(revision=self.revision,template=self.template_hash,serialized=sha(encode(b)),
                    prompt=local,formatting=local-raw,allowance=extra,input=local+extra,
                    output=256,expected_completion=self.count('{"action":"click","target":"#blue"}'))

def cost(est,rates):
    need(len(rates)==6 and all(x is not None for x in rates))
    n=est['input']
    exposure=sum(nano(rate)*count for rate,count in zip(rates,(n,256,n,n,256,1)))
    need(0<exposure<=5000000)
    return dict(estimated=est['prompt']*nano(rates[0])+est['expected_completion']*nano(rates[1]),maximum=exposure)

def containment(key_limit,remaining,account,exposure):
    need(all(type(i) is int for i in (key_limit,remaining,account,exposure)))
    need(0<exposure<=min(account,remaining) and remaining<=key_limit<=20000000)

def compare(est,result,report,maximum):
    need(result['measurement']=='native' and result['input_tokens']<=est['input'] and result['output_tokens']<=256)
    need(report['generation']==result['response_id'] and report['route']==ROUTE and report['model']==MODEL)
    need(Decimal(str(report['cost']))==Decimal(result['reported_usd']) and nano(report['cost'])<=maximum)
    return dict(prompt_delta=result['input_tokens']-est['prompt'],completion_delta=result['output_tokens']-est['expected_completion'])

