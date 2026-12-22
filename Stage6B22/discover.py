import json,urllib.request as u,datetime
ids=[m["id"] for m in json.load(open("cohort.json"))]
base="https://openrouter.ai/api/v1/models"
def get(url):
    return json.load(u.urlopen(url,timeout=20))["data"]
catalog={m["id"]:m for m in get(base)}
out={}
for i in ids:
    url=base+"/"+i+"/endpoints"
    x=get(url)
    out[i]=dict(url=url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),catalog=catalog.get(i),routes=x["endpoints"])
    print(i,len(x["endpoints"]),bool(catalog.get(i)))
open("snapshot.refresh.json","w").write(json.dumps(out,indent=2))

