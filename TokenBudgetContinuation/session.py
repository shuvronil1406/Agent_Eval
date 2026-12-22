from control import *
from wire import Wire
from tempfile import TemporaryDirectory
from observer import observer
import re

class Session:
    def __init__(self,bank,adapter,cell):
        validate(cell)
        self.cell=cell
        self.bank=bank
        self.adapter=adapter
        self.mock=bank._scope=="fixture"
        check(self.mock or (type(adapter) is Wire and provider.permitted()),"authorization")
        self.mode="fixture" if self.mock else "token_budget"
        self.ledger=self
        self.experiment="token-budget-v1"
        self.identity=dict(experiment_id=self.experiment,run_id="unit-"+str(cell["matched_unit"]),config_id=cell["config"],position=cell["order"],experiment_manifest_hash=PLAN,cell_hash=cell["cell_hash"])
        c=C[cell["config"]]
        self.profile=seal(dict(model=c["model"],provider=c["route"],provider_label=P["provider"],
            reasoning=c["mode"],max_completion_tokens=cell["generation"]["max_tokens"],binding=c["hash"]))
        self.error=None
        self.history=[]
        self.rows=[]
        self.emit=lambda e:None
    def release(self,row):
        with self.bank.tx() as db:
            check(db.execute("select state from provider_grants where id=?",(row["id"],)).fetchone()[0]=="confirmed","unsettled")
            db.execute("create table if not exists dispatchbudgetext(id text primary key)")
            check(db.execute("insert or ignore into dispatchbudgetext values(?)",(row["id"],)).rowcount==1,"duplicate dispatch")
    def snapshot(self):
        with self.bank.tx() as db:rows=self.bank.rows(db)
        spent=sum(x["actual"] or 0 for x in rows)
        pending=sum(x["maximum"] for x in rows if x["state"] in ("pending","uncertain"))
        return dict(approved_usd=usd(100000000),posted_usd=usd(spent),remaining_usd=usd(max(0,AVAILABLE-exposure(rows))),
                    reserved_usd=usd(pending),pending_usd=usd(pending))
    def attempt(self,obs):
        check(len(self.rows)<12,"pilot_budget")
        from boundary import admit
        raw,req,t=admit(self,obs)
        p=req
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
            row.update(pacing_seconds=getattr(self.adapter,"spacing",0),pacing_wait_ms=getattr(self,"pace_ms",0))
            if status==429:
                reset=getattr(self.adapter,"reset_after",0)
                row.update(retry_after_seconds=max(cooldown(delay),reset),reset_after_seconds=reset,retry_header_present=delay is not None)
                explicit=(not data.get("id") and not data.get("choices") and data.get("usage") is None and data.get("cost") is None and data.get("total_cost") is None and not data.get("model") and not data.get("provider") and isinstance(data.get("error"),dict) and str(data["error"].get("code"))=="429")
                row["rate_candidate"]=explicit
            row.update(http=status,accepted=status==200,latency_ms=round((time.monotonic()-start)*1000,2))
            row["response_identity"]=self.bank.capture(req,"response",data)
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
                    row["refused"]=bool(first["message"].get("refusal"))
            finally:
                if gen:
                    with self.bank.tx() as db:
                        db.execute("create table if not exists receiptsbudgetext(id text primary key,generation text unique,record text)")
                        db.execute("insert into receiptsbudgetext values(?,?,?)",(req["id"],gen,json.dumps(row)))
                started=time.monotonic()
                try:
                    if self.mock:bill=self.adapter.bill(gen) if gen else {}
                    elif gen:
                        from billing import poll
                        bill=poll(self.bank,row,gen)
                    else:bill={}
                finally:row["billing_wait_ms"]=round(1000*(time.monotonic()-started),3)
                row["generation_identity"]=self.bank.capture(req,"generation",bill)
                if bill.get("total_cost") is not None and bill.get("id")==gen:
                    amount=nano(bill["total_cost"])
                    row["independent_nano"]=amount
            if gen and not self.mock:
                with self.bank.tx() as db:
                    check(db.execute("select kind from outcomesbudgetext where h=? order by n desc",(row["generation_hash"],)).fetchone()[0]=="verified","billing evidence")
            if status==429 and row.get("rate_candidate") and gen is None and amount is None and self.intact() and all(row.get(k) is None for k in ("reported_usd","total_tokens","input_tokens","output_tokens","raw_action")):row["bounded_rate"]=True
            check(status==200,"http rejection")
            check(gen and amount is not None,"unresolved billing")
            check(amount<=p["maximum"] and amount<=p["exposure_nano"],"excess")
            check(row["reported_usd"] is not None and nano(row["reported_usd"])==amount,"disputed")
            row["simulated_usd" if self.mock else "confirmed_usd"]=usd(amount)
            identity.validate(p["mapping"],[row["response_identity"],row["generation_identity"]],P)
            row.update(provider=P["provider"],effective_model=bill["model"],verified_route="FP8 pinned, provider and tier consistent",
                independent_quantization=row["generation_identity"]["quantization"],effective_service_tier=bill.get("service_tier"),
                independent_reasoning=bill.get("native_tokens_reasoning"))
            if not self.mock:check(all(bill.get("native_tokens_"+k)!=None for k in ("prompt","completion")),"native usage")
            check(row["measurement"]=="native","missing usage")
            for field,bkey in [("input_tokens","prompt"),("output_tokens","completion"),("reasoning_tokens","reasoning"),("cached_tokens","cached")]:
                n=bill.get("native_tokens_"+bkey)
                if n is not None and row[field] is not None:check(row[field]==n,"usage disagreement")
            check(row["input_tokens"]<=p["input"] and row["output_tokens"]<=p["output"],"unsafe estimate")
            q=row["reasoning_tokens"]
            check(not (q and p["reasoning"]=="off"),"reasoning mismatch")
            if q and p["reasoning"]=="on":row["effective_reasoning"]="on"
            row["reasoning_evidence"]="unverified" if q is None else "positive" if q else "zero observed"
            if status==429:
                check(not choices and self.intact(),"rejection conflict")
                row["status"]="reconciled_rejection"
            else:check("raw_action" in row,"no response")
            if status==200:row["status"]="complete"
        except Blocked as exc:error=str(exc)
        except Exception:error="ambiguous delivery or invalid evidence"
        finally:
            if row["status"]=="interrupted" and not error:error="interruption"
            try:self.bank.complete(req,row,gen,amount,error)
            finally:self.emit(row.copy())
        return row
    def call(self,obs):
        try:
            x=self.attempt(obs)
            if x["status"]=="reconciled_rejection":raise Blocked("reconciled_rejection")
            self.history.append(x)
            return x
        except Blocked as err:
            self.error=str(err)
            if self.rows and self.rows[-1]["billing_status"]=="uncertain":self.history.append(self.rows[-1])
            raise


def cooldown(value):
    from email.utils import parsedate_to_datetime
    try:return max(60,int(value) if str(value).isdigit() else math.ceil(parsedate_to_datetime(value).timestamp()-time.time()))
    except Exception:return 60
