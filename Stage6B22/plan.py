from admission import *

db=read("MOE_MODEL_REGISTRY.json")
prior=read("../Stage6B2/LIVE_REQUEST_PLAN.json")
plans=[]
for c in db["configs"]:
    obs=json.loads(prior["requests"][0]["body"]["messages"][1]["content"])
    plans.append(dict(id=c["id"],body=prepare(db,c,obs),decision=preflight(db,c,obs)))
save("REQUEST_EXAMPLES.json",plans)
save("VERIFICATION_PLAN.json",dict(authorized=False,automatic_retries=0,fallback=False,
    max_in_flight=1,cap_usd="0.020",per_call_usd="0.005",slots=[
        dict(slot=i,configuration=c,example=next(x["decision"]["payload"] for x in plans if x["id"]==c)
             if i<3 else None,observation="blue button" if i<3 else "F1-1 L0 fresh public frame")
        for i,c in enumerate(["M4","M5","M4","M4"],1)]))

