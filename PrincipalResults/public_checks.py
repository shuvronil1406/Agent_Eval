"""Public GETs only. No provider credentials, account calls or inference."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json,urllib.request,hashlib
D=Path(__file__).resolve().parent
reg=json.loads((D.parent/'Stage6B22/MOE_MODEL_REGISTRY.json').read_bytes())
def get(url):
    try:
        req=urllib.request.Request(url,headers={'Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=25) as res:raw=res.read(20000000)
        return json.loads(raw),hashlib.sha256(raw).hexdigest()
    except Exception as e:return {},type(e).__name__+str(getattr(e,'code',''))
urls={'catalog':'https://openrouter.ai/api/v1/models'}
for m in reg['models']:
    hf=m['sources'][0].split('.co/')[1]
    urls[m['id']]=m['sources'][2]
    urls[hf+'#card']='https://huggingface.co/api/models/'+hf
    urls[hf+'#config']=m['sources'][0]+'/raw/main/config.json'
with ThreadPoolExecutor(5) as pool:docs=dict(zip(urls,pool.map(get,urls.values())))
out={'utc':datetime.now(timezone.utc).isoformat(),'sources':{k:[v,docs[k][1]] for k,v in urls.items()},'models':{}}
for m in reg['models']:
    mid=m['id'];hf=m['sources'][0].split('.co/')[1]
    card=docs[hf+'#card'][0];conf=docs[hf+'#config'][0];conf=conf.get('text_config',conf)
    ep=docs[mid][0].get('data',{})
    cat=next((r for r in docs['catalog'][0].get('data',[]) if r['id']==mid),{})
    row=out['models'][mid]=dict(card=card.get('id'),revision=card.get('sha'),license=card.get('cardData',{}).get('license'),architecture={k:v for k,v in conf.items() if k in ['model_type','num_experts','num_local_experts','num_experts_per_tok','n_routed_experts','n_shared_experts','architectures','num_experts_per_token','enable_moe_block','top_k_experts']},catalog={k:cat.get(k) for k in ['id','canonical_slug','hugging_face_id','context_length','reasoning','supported_parameters']},endpoint_id=ep.get('id'),routes=[{k:r.get(k) for k in ['model_id','tag','provider_name','status','pricing','quantization','max_completion_tokens','context_length','supported_parameters','service_tier']} for r in ep.get('endpoints',[]) if r['tag']==m['preferred'] or r['tag'] in [c['route'] for c in reg['configs'] if c['model']==mid]])
    print(mid,row['license'],row['architecture'],row['catalog']['canonical_slug'],row['catalog']['reasoning'],[(r['tag'],r['model_id'],r['pricing'],r['status'],r['max_completion_tokens']) for r in row['routes']])
print('unavailable',[(k,v[1]) for k,v in docs.items() if not v[0]])
(D/'PUBLIC_ROUTES.json').write_text(json.dumps(out,indent=2),encoding='utf8')
