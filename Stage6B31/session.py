from control import *
from wire import Wire
from tempfile import TemporaryDirectory
from observer import observer
import re

class Session:
    def __init__(self,bank,adapter):
        self.bank=bank
        self.adapter=adapter
        self.mock=bank._scope=="fixture"
        check(self.mock or (type(adapter) is Wire and provider.permitted()),"authorization")
        self.mode="simulated_diagnostic" if self.mock else "live_integration_diagnostic"
        self.ledger=self
        self.experiment=P["experiment"]
        self.identity=dict(experiment_id=self.experiment,run_id="continuation-631",config_id=P["steps"]["C"])
        c=C[P["steps"]["C"]]
        self.profile=seal(dict(model=c["model"],provider=c["route"],provider_label=P["provider"],
            reasoning=c["mode"],max_completion_tokens=256,binding=c["hash"]))
        self.history=[]
        self.rows=[]
        self.emit=lambda e:None
    def snapshot(self):
        rows=[x for x in self.bank.monitor() if x["scope"]==self.bank._scope]
        spent=sum(x["actual"] or 0 for x in rows)
        pending=sum(x["maximum"] for x in rows if x["state"] in ("pending","uncertain"))
        return dict(approved_usd=usd(P["cap"]),posted_usd=usd(spent),remaining_usd=usd(max(0,P["cap"]-sum(x["maximum"] for x in rows))),
                    reserved_usd=usd(pending),pending_usd=usd(pending))
    def attempt(self,step,obs,parent=None):
        check(len(self.rows)<9,"integration_budget")
        meta,room=self.adapter.metadata()
        raw,p=quote(step,obs,meta,room)
        req,t=self.bank.reserve63(raw,p,parent)
        row=dict(req,request_id=req["id"],request_hash=req["payload"],status="reserved",mode=self.mode,
            estimate_max_usd=usd(req["maximum"]),input_bound=req["input"],simulated_usd=None,confirmed_usd=None,
            billing_status="pending",accepted=None,effective_reasoning=None,reported_usd=None,parameters=json.loads(raw)["reasoning"],
            effective_model=None,provider=None,verified_route=None,reasoning_tokens=None,input_tokens=None,output_tokens=None,total_tokens=None)
        self.rows.append(row)
        self.emit(row.copy())
        amount=gen=error=None
        start=time.monotonic()
        row.update(status="interrupted",billing_status="uncertain")
        try:
            status,data,delay=self.adapter.send(self.bank,raw,req,t)
            row.update(http=status,accepted=status==200,latency_ms=round((time.monotonic()-start)*1000,2))
            row["response_identity"]=self.bank.capture(req,"response",data)
            if status in (429,503) and not parent and not data.get("id") and self.adapter.rejection(status,data):
                check(delay is None or str(delay).isdigit(),"retry delay")
                row["status"]="rejected"
                amount=0
            else:
                generation=data.get("id")
                if isinstance(generation,str) and re.fullmatch(r"gen-[A-Za-z0-9_-]+",generation):gen=generation
                if gen:
                    row["response_id"]=sha(gen.encode())
                    row["generation_hash"]=row["response_id"]
                try:
                    row.update(usage(data))
                    choices=data.get("choices") or []
                    if choices:
                        first=choices[0]
                        text=first["message"].get("content") or ""
                        check(isinstance(text,str) and not re.search(r"(?i)<think|</think|sk-or-|bearer |openrouter_api_key",text),"unsafe content")
                        row["raw_action"]=text
                        row["completion"]=first.get("finish_reason")
                finally:
                    bill=self.adapter.bill(gen) if gen else {}
                    row["generation_identity"]=self.bank.capture(req,"generation",bill)
                    if bill.get("total_cost") is not None and bill.get("id")==gen:
                        amount=nano(bill["total_cost"])
                        row["independent_nano"]=amount
                check(status==200,"http rejection")
                check(gen and amount is not None,"unresolved billing")
                check(amount<=p["maximum"] and amount<=p["exposure_nano"],"excess")
                check(row["reported_usd"] is not None and nano(row["reported_usd"])==amount,"disputed")
                row["simulated_usd" if self.mock else "confirmed_usd"]=usd(amount)
                identity.validate(p["mapping"],[row["response_identity"],row["generation_identity"]],P)
                row.update(provider=P["provider"],effective_model=bill["model"],verified_route="FP8 pinned, provider and tier consistent",
                    independent_quantization=row["generation_identity"]["quantization"],effective_service_tier=bill.get("service_tier"),
                    independent_reasoning=bill.get("native_tokens_reasoning"))
                check(row["measurement"]=="native","missing usage")
                for field,bkey in [("input_tokens","prompt"),("output_tokens","completion"),("reasoning_tokens","reasoning"),("cached_tokens","cached")]:
                    n=bill.get("native_tokens_"+bkey)
                    if n is not None and row[field] is not None:check(row[field]==n,"usage disagreement")
                check(row["input_tokens"]<=p["input"] and row["output_tokens"]<=256,"unsafe estimate")
                q=row["reasoning_tokens"]
                check(not (q and p["reasoning"]=="off"),"reasoning mismatch")
                if q and p["reasoning"]=="on":row["effective_reasoning"]="on"
                row["reasoning_evidence"]="unverified" if q is None else "positive" if q else "zero observed"
                check("raw_action" in row,"no response")
                if step!="C":
                    action,err,_,_=port.runner.decide("L0",row["raw_action"],obs,[])
                    row["parsed"]=None if err else action.to_dict()
                    row["blue_click"]=not err and action.action=="click" and action.target=="#blue"
                    row["parse_error"]=bool(err)
                row["status"]="complete"
        except Blocked as exc:error=str(exc)
        except Exception:error="ambiguous delivery or invalid evidence"
        finally:
            if row["status"]=="interrupted" and not error:error="interruption"
            row["remaining_admission_nano"]=P["cap"]-req["slot"]*P["reserve"]
            row["remaining_diagnostic_nano"]=P["cap"]-25140-sum(x.get("independent_nano",0) for x in self.rows)
            try:self.bank.complete(req,row,gen,amount,error)
            finally:self.emit(row.copy())
        if row["status"]=="rejected":
            time.sleep(int(delay or 0))
            return self.attempt(step,obs,req["id"])
        return row
    def call(self,obs):
        try:
            x=self.attempt("C",obs)
            self.history.append(x)
            return x
        except Blocked:
            if self.rows and self.rows[-1]["billing_status"]=="uncertain":self.history.append(self.rows[-1])
            raise
    def run(self,folder):
        self.attempt("B",OBS)
        with observer() as (url,listen), port.runner.Browser() as b:
            ui=b.browser.new_page()
            ui.goto(url)
            result=port.episode(b,port.runner.TASKS[P["task"]],P["level"],self,folder,listen)
            events=port.recording(folder)
            ui.locator("pre").filter(has_text=events[-1]["event_type"]).wait_for(timeout=5000)
            check("observation_generated" in ui.inner_text("pre"),"dashboard")
            check("live_integration_diagnostic" in ui.inner_text("pre") or self.mock,"mode")
            ui.close()
        return dict(outcome=result,stop=events[-1].get("reason",events[-1]["event_type"]),dashboard=True,replay=True)


