"""Optional unauthenticated public catalog GETs only. Never used by the planner."""
from baseline import *
import http.client,datetime,re
def get(path):
    con=http.client.HTTPSConnection("openrouter.ai",timeout=20)
    try:
        con.request("GET","/api/v1/models"+path)
        response=con.getresponse()
        need(response.status==200)
        return json.load(response)["data"]
    finally:con.close()
if __name__=="__main__":
    catalog={x["id"]:x for x in get("")}
    out={}
    for m in read(R/"Stage6B22/MOE_MODEL_REGISTRY.json")["models"]:
        mid=m["id"]
        need(re.fullmatch("[a-z0-9.-]+/[a-z0-9.-]+",mid))
        path="/"+mid+"/endpoints"
        routes=get(path)["endpoints"]
        route=[r for r in routes if r["tag"]==m["preferred"]]
        need(len(route)==1)
        x=catalog[mid]
        out[mid]=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source="https://openrouter.ai/api/v1/models"+path,
            catalog={k:x.get(k) for k in ("id","canonical_slug","is_open_weight","reasoning","supported_parameters","architecture")},route=route[0])
        print(mid,x["canonical_slug"],route[0]["tag"],route[0]["pricing"],route[0]["status"],route[0]["uptime_last_1d"])
    name="PROVIDER_PRICING_SNAPSHOT.json"
    save("refresh.review.json" if (D/name).exists() else name,out)

