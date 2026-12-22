"""Read-only local report. No dashboard object or credential required."""
from authority import Authority,PROJECT,APPROVED,sqlite3,closing,json
def report():
    Authority()
    data=dict(authorized=bool(APPROVED),inference_enabled=False,actual=[],simulated=[])
    if not PROJECT.exists():return dict(data,ledger="uninitialized")
    with closing(sqlite3.connect(PROJECT.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        tables={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
        if 'provider_grants' in tables:
            data['actual']=[dict(x) for x in db.execute("""select route,model,state,maximum as reserved_nano,actual as charged_nano
              from provider_grants where scope='actual'""")]
        if 'requests' in tables:
            data['simulated']=[dict(x) for x in db.execute("""select model,status,sum(maximum) as reserved_nano,
                sum(actual) as charged_nano from requests where simulated=1 group by model,status""")]
    return data
if __name__=='__main__':print(json.dumps(report(),indent=2))
