"""No dispatch. Validate the last public frame and simulate incomplete metadata."""
from test_unit import Fake
from analysis_block import *
events=port.runner.replay(PRIVATE/"ep25",complete=False)
obs={k:events[-1][k] for k in port.runner.CONTRACT["public"]}
cell=CELLS[14]
check(cell["order"]==25,"position")
meta,room=Fake().metadata()
raw,p=quote(cell,obs,meta,room)
results={}
for k in ("routes","catalog","reasoning"):
    try:quote(cell,obs,{a:v for a,v in meta.items() if a!=k},room)
    except KeyError:results[k]="KeyError before grant"
check(len(results)==3,"fixture")
print("Synthetic metadata only",results,"last public observation serializes",bool(raw))
