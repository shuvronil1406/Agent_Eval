"""Atomic admission and simulated provider reconciliation. No paid authority."""
import sys
import time
import threading
from contextlib import contextmanager
from decimal import Decimal, ROUND_CEILING
from uuid import uuid4

from transport import (Blocked, Credential, HOME, HTTPS, RATES, decode, fingerprint,
                       payload, require, usage)

sys.path.insert(0,str(HOME.parent/"Benchmark_V2"))
import experiment
from finance import Ledger, DEFAULT, units, usd

VERSION="6A.1.1"
FREEZE="18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b"


def nano(amount):
    value=Decimal(str(amount))
    require(value.is_finite() and 0<=value<=1000000,"invalid_cost")
    return int((value*10**9).to_integral_value(rounding=ROUND_CEILING))


def bound(config,inputs):
    rates=config.get("pricing")
    require(isinstance(rates,dict) and set(rates)==set(RATES) and
            all(rates[k] is not None for k in RATES),"unknown_price")
    require(config["status"]=="mock" and config["pricing_verified_at"]=="fixture","unverified_price")
    n=config["max_completion_tokens"]
    require(0<inputs and inputs+n<=config["context"],"context_limit")
    # Deliberate upper envelope. Unknown is never interpreted as a free component.
    counts=(inputs,n,n,inputs,inputs,1)
    return sum(nano(rates[k])*c for k,c in zip(RATES,counts))


class Admission(Ledger):
    """Extend the accepted transaction with a project-wide unresolved-liability hold."""
    @contextmanager
    def transaction(self):
        with super().transaction() as db:
            if db.execute("select 1 from sqlite_master where type='table' and name='requests'").fetchone():
                db.execute("""CREATE TEMP TRIGGER integration_hold BEFORE INSERT ON requests
                    WHEN EXISTS(SELECT 1 FROM requests WHERE status IN ('reserved','uncertain','excess'))
                    BEGIN SELECT RAISE(ABORT,'liability'); END""")
            yield db

    def reserve(self,*args,**kwargs):
        import sqlite3
        try:
            return super().reserve(*args,**kwargs)
        except sqlite3.IntegrityError as exc:
            if str(exc)=="liability":return False
            raise


def mock_profile(candidate):
    profile=dict(candidate,provider="fixture",provider_label="Fixture",status="mock",
        supported=["max_completion_tokens","temperature","top_p","reasoning"],context=32768,
        pricing=dict(zip(RATES,("0.0000001","0.0000004","0","0.00000001","0.0000001","0"))),
        pricing_verified_at="fixture")
    del profile["hash"]
    return dict(profile,hash=fingerprint(profile))


def simulation(experiment_id,cap="0.05",request="0.005",*,test_db=None):
    # The application uses the benchmark's single PROJECT. Tests inject a temporary path.
    file=experiment.PROJECT if test_db is None else test_db
    if not file.exists() and any(file.parent.glob("*/runs/*")):
        raise Blocked("missing_project_ledger")
    file.parent.mkdir(parents=True,exist_ok=True)
    require(0<units(cap)<=units(DEFAULT["stages"]["integration"]) and
            0<units(request)<=units("0.005"),"simulation_limit")
    return Admission(file,dict(**DEFAULT,stage="integration",experiment_id=experiment_id,
                              experiment=cap,model=cap,run=cap,request=request))


class Gateway:
    def __init__(self,profile,ledger,wire,secret,run_id=None,emit=lambda e:None):
        self.profile=profile.copy()
        require(ledger.experiment and ledger.stage=='integration' and ledger.file,
                'integration_ledger_required')
        self.ledger=ledger
        self.wire=wire
        self.secret=secret
        self.emit=emit
        self.cancelled=threading.Event()
        self.identity=dict(experiment_id=ledger.experiment,config_id=profile["config_id"],
                           run_id=run_id or uuid4().hex)
        self.history=[]
        with ledger.transaction() as db:
            db.execute("CREATE TABLE IF NOT EXISTS integration_ids(id TEXT PRIMARY KEY,request TEXT UNIQUE)")

    def cancel(self):
        self.cancelled.set()
        if hasattr(self.wire,"cancel"):
            self.wire.cancel()

    def _claim(self,identifier,request):
        with self.ledger.transaction() as db:
            return db.execute("INSERT OR IGNORE INTO integration_ids VALUES(?,?)",
                              (identifier,request)).rowcount==1

    def call(self,obs,*,stream=False,retries=0):
        require(self.profile["status"]=="mock" and not isinstance(self.wire,HTTPS),
                "stage_6b_not_authorized")
        require(not self.ledger.snapshot()['blocked'],'budget_or_pending')
        require(type(retries) is int and 0<=retries<=1,"retry_limit")
        msg=payload(self.profile,obs,stream)
        import json
        raw=json.dumps(msg,ensure_ascii=False)
        require(self.secret.safe(raw),"credential_in_request")
        # Simulation only. Remote admission requires verified provider framing and tokenizer bounds.
        inputs=len(raw.encode())+128
        max_nano=bound(self.profile,inputs)
        require(max_nano>0,"unknown_price")
        parent=None
        for retry in range(retries+1):
            require(not self.cancelled.is_set(),"cancelled")
            request=uuid4().hex
            if not self.ledger.reserve(request,self.identity,usd(max_nano),retry,retries,parent):
                raise Blocked("budget_or_pending")
            row=dict(request_id=request,retry_of=parent,measurement="unknown",status="reserved",
                     estimate_max_usd=usd(max_nano),input_bound=inputs,request_hash=fingerprint(msg),
                     config_hash=self.profile["hash"],simulated=True)
            self.emit(row.copy())
            start=time.perf_counter()
            charge=None
            reason=None
            result=None
            verified_failure=False
            try:
                status,body=self.wire(msg,self.profile["timeout"],self.cancelled)
                require(type(status) is int and isinstance(body,dict),"invalid_response")
                require(self.secret.safe(json.dumps(body,default=str,ensure_ascii=False)),"credential_echo")
                identifier=body.get("id")
                if isinstance(identifier,str) and 0<len(identifier)<=180:
                    import re
                    if re.fullmatch(r"[\w.-]+",identifier):
                        require(self._claim(identifier,request),"duplicate_generation")
                        row["response_id"]=identifier
                # Reconcile any reported cost, including failures and invalid routes.
                amount=(body.get("usage") or {}).get("cost")
                if amount is not None:
                    charge=usd(nano(amount))
                    row["reported_usd"]=str(amount)
                row.update(usage(body))
                verified_failure=status in (429,503) and charge is not None and body.get("error",{}).get("code")==status
                result=decode(status,body,self.profile,self.secret)
                row.update({k:v for k,v in result.items() if k!="raw_action"})
                require(not self.cancelled.is_set(),"interrupted")
                require(charge is not None,"pending_billing")
                require(result["measurement"]=="native","unknown_usage")
                require(result["input_tokens"]<=inputs and
                        result["output_tokens"]<=self.profile["max_completion_tokens"],"limit_mismatch")
            except Blocked as exc:
                reason=self.secret.clean(str(exc))
            except TimeoutError:
                reason="timeout"
            except (InterruptedError,KeyboardInterrupt):
                reason="interrupted"
            except OSError:
                reason="network"
            except Exception:
                reason="invalid_response"
            row["latency_ms"]=round((time.perf_counter()-start)*1000,3)
            if charge is not None and units(charge)>max_nano:
                reason="excess"
            self.ledger.settle(request,charge,failed=reason is not None)
            row.update(status=reason or "complete",billing_status=("pending" if reason=="pending_billing"
                       else "uncertain" if charge is None else "excess" if reason=="excess" else "posted"),
                       simulated_usd=charge)
            self.history.append(row)
            self.emit(row.copy())
            if not reason:
                return result
            if retry<retries and verified_failure and reason in ("rate_limit","unavailable"):
                parent=request
                continue
            raise Blocked(reason)

