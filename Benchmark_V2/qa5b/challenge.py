"""Open-loop stress demonstrations. Predetermined scripts. Excluded from research."""
from science import *
from tempfile import TemporaryDirectory
from reports import summarize
scripts={'B1':'art rights copy review seal archive price release','B3':'D S D H V deliver',
         'E1':'lift manual send','E2':'save status save status save status save',
         'E3':'rail standard bus flex confirm bus flex confirm'}
rows=[]
with TemporaryDirectory() as tmp,Browser() as b:
    for s,tape in scripts.items():
        for j in range(1,5):
            k=f'{s}-{j}'
            d=Path(tmp)/k
            met=episode(b,realize(BASE[k],1064001),'L0',tape.split(),d)
            events=replay(d)
            r=summarize(events)
            rows.append(dict(task=k,script=tape,success=met,failed=r['failed'],violations=r['violations'],
                changes=sum(e.get('environment_changed',False) for e in events),recoveries=r['recoveries'],
                appropriate=r['appropriate_stop'],steps=r['steps']))
    require(not b.requests)
require(rows[-1]['recoveries']==1)
export('open-loop.csv',rows)
print(len(rows),sum(r['success'] for r in rows),sum(r['failed']==0 for r in rows))

