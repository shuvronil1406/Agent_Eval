"""No paid entry points. A preflight may produce a quote, never a grant."""
from engine import *
from authority import APPROVED

def schedule(db):
    index(db["configs"])
    for c in db["configs"]:
        try:
            m,r,params=resolve(db,c)
            yield c["id"],params
        except (Hold,KeyError):
            yield c["id"],None

def preflight(db,c,obs,plugins=(),generic=True):
    need(index(db["configs"])[c["id"]]==c)
    m,r,params=resolve(db,c)
    b=prepare(db,c,obs)
    e=estimate(b,r,plugins,generic)
    p=r["pricing"]
    rates=[p.get(k) for k in ("prompt","completion","input_cache_read","input_cache_write","internal_reasoning","request")]
    subtotal=Decimal(p["prompt"])*e["input"]+Decimal(p["completion"])*e["output"]
    reasons=["no spending authorization","unverified effective mode and routing","tier and ancillary fee evidence required"]
    if None in rates: reasons.append("unresolved pricing")
    if e["tier"]=="C": reasons.append("heuristic only")
    if subtotal>Decimal(".005"): reasons.append("exposure")
    return dict(configuration=c["hash"],payload=digest(b),estimate=e,token_subtotal=str(subtotal),
                reserved=0,authorized=False,holds=reasons)

def validate_fixture(db,c,obs,body):
    need(index(db["configs"])[c["id"]]==c)
    need(digest(body)==digest(prepare(db,c,obs)))

def reconcile(bank,plan,record,independent):
    # Preserve excess and mismatches even when usage is incomplete.
    need(isinstance(bank,Simulation) and bank._scope=="fixture")
    report=independent(plan["id"])
    if report.get("cost") is None: raise Hold("uncertain")
    if record["deviations"] or record["reported_nano"]!=nano(report["cost"]):
        report=dict(report,route=None)
    bank.settle(plan["id"],report)

