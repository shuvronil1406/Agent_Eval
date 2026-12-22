from delivery import reconstruct
import json,http.client
from pathlib import Path
def line(x):return b'data: '+json.dumps(x).encode()+b'\r\n\r\n'
a=line(dict(id='gen-demo',provider='DeepInfra',model='fixture',choices=[{'index':0,'delta':{'content':'{"act'}}]))
b=line(dict(id='gen-demo',choices=[{'index':0,'delta':{'content':'ion":"wait"}'},'finish_reason':'stop'}]))
c=line(dict(choices=[],usage={'completion_tokens':10}))
end=b'data: [DONE]\n'
assert reconstruct(b': OPENROUTER PROCESSING\n'+a+b+c+end)['choices'][0]['message']['content']=='{"action":"wait"}'
for data in [a+b+c,a+b+end,a+c+end,a+b+c+line(dict(error=True))+end,a+b+line(dict(id='other'))+c+end]:
    try:reconstruct(data)
    except (ValueError,http.client.IncompleteRead):pass
    else:raise AssertionError
Path('STREAM_TEST.json').write_text(json.dumps(dict(simulated=True,valid=1,rejected=5)))
