"""Short offline diagnostics. Uses neither the production ledger nor any HTTP client."""
from engine import *
from admission import validate_fixture
from episode_port import runner, episode, recording, Blocked
from gateway import usd
from tempfile import TemporaryDirectory

class Gateway:
    mode="simulated_diagnostic"
    mock=True
    experiment="6B.2.2"
    def __init__(self,db,c,path,actions):
        self.db,self.c,self.actions=db,c,iter(actions)
        m,r,_=resolve(db,c)
        self.route=r
        self.profile=seal(dict(model=c["model"],provider=c["route"],provider_label=r["provider_name"],
            reasoning=c["mode"],max_completion_tokens=c["output"],binding=c["hash"]))
        self.identity=dict(experiment_id=self.experiment,run_id=uuid4().hex,config_id=c["id"])
        self.history=[]
        self.ledger=self
        self.bank=Simulation(path/"simulation.sqlite")

    def snapshot(self):
        rows=self.bank.monitor()
        spent=sum(x["actual"] or 0 for x in rows)
        pending=sum(x["maximum"] for x in rows if x["state"] in ("pending","uncertain"))
        return dict(approved_usd=usd(20000000),posted_usd=usd(spent),remaining_usd=usd(max(0,20000000-spent-pending)),
                    reserved_usd=usd(pending),pending_usd=usd(pending))

    def call(self,obs):
        action=next(self.actions,None)
        if action is None: raise Blocked("integration_budget")
        body=prepare(self.db,self.c,obs)
        validate_fixture(self.db,self.c,obs,body)
        r=self.route
        e=estimate(body,r)
        p=r["pricing"]
        # Deliberately fictional ancillary prices for exercising the ledger only.
        rates=[p["prompt"],p["completion"],p.get("input_cache_read","0.0000001"),"0.0000001","0.0000001","0.000001"]
        try:
            req=self.bank.plan(self.c,body,e,r,rates)
            token=self.bank.reserve(req,body)
        except Hold: raise Blocked("integration_budget")
        row=dict(request_id=req["id"],request_hash=digest(body),status="reserved",mode=self.mode,
            estimate_max_usd=usd(req["maximum"]),input_bound=e["input"],route=r["tag"],model=self.c["model"],
            simulated_usd=None,confirmed_usd=None,billing_status="pending",parameters=body.get("reasoning"),
            reasoning_requested=self.c["mode"],effective_reasoning=None,accepted=None,reasoning_tokens=None,
            reasoning_available=False,verification_evidence=None,deviations=[],model_capability=resolve(self.db,self.c)[0]["reasoning"],
            provider_capability=r["supported_parameters"],input_tokens=None,output_tokens=None,total_tokens=None,
            cache_read_tokens=None,cache_write_tokens=None,context_utilization=None,reported_usd=None)
        self.emit(row.copy())
        self.bank.consume(req,body,token)
        generation=uuid4().hex
        self.bank.settle(req["id"],dict(generation=generation,route=r["tag"],model=self.c["model"],cost="0.000001"))
        row.update(status="complete",simulated_usd="0.000001",billing_status="fixture",latency_ms=12,
                   raw_action=json.dumps(action),response_id=generation,completion="stop")
        self.history.append(row)
        self.emit(row.copy())
        return row

def diagnostic(browser,db,c,listener=lambda e:None,task="F1-1",level="L0",actions=None):
    with TemporaryDirectory() as folder:
        path=Path(folder)
        g=Gateway(db,c,path,actions or [{"action":"wait"}]*2)
        episode(browser,runner.TASKS[task],level,g,path/"trace",listener)
        events=recording(path/"trace")
        return events,g.history

if __name__=="__main__":
    db=read("MOE_MODEL_REGISTRY.json")
    with runner.Browser() as browser:
        evidence=[]
        for c in db["configs"]:
            events,rows=diagnostic(browser,db,c)
            evidence.append(dict(id=c["id"],requests=rows,events=events))
        save("SIMULATED_REPLAY.json",evidence)

