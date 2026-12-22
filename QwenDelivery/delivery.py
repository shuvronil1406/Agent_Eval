import json
from decimal import Decimal
from http.client import IncompleteRead
def reconstruct(raw):
    identity={};parts=[];usage=None;finish=None;done=False;refusal=False
    for line in raw.splitlines():
        if not line or line.startswith(b':'):continue
        if done or not line.startswith(b'data:'):raise ValueError('framing')
        block=line[5:].strip()
        if block==b'[DONE]':done=True;continue
        event=json.loads(block,parse_float=Decimal)
        if event.get('error'):raise ValueError('stream error')
        for k in ('id','model','provider','service_tier','quantization','revision'):
            val=event.get(k)
            if val is not None and identity.setdefault(k,val)!=val:raise ValueError('identity')
        if event.get('usage') is not None:
            if usage is not None and usage!=event['usage']:raise ValueError('usage conflict')
            usage=event['usage']
        for c in event.get('choices',[]):
            if c.get('index')!=0 or c.get('error'):raise ValueError('choice')
            d=c.get('delta') or {}
            if d.get('refusal'):refusal=True
            if d.get('content'):
                if finish or not isinstance(d['content'],str):raise ValueError('content')
                parts.append(d['content'])
            if c.get('finish_reason'):
                if finish and c['finish_reason']!=finish:raise ValueError('finish')
                finish=c['finish_reason']
    if not done or not finish or not usage or not all(identity.get(k) for k in ('id','model','provider')):raise IncompleteRead(b'')
    return dict(identity,usage=usage,choices=[dict(message=dict(content=''.join(parts),refusal=refusal),finish_reason=finish)])
