"""Run frozen episode bytecode with a per-call transport and recording interface."""
import json
import types
from uuid import uuid4
from gateway import Gateway, Blocked, VERSION, FREEZE, experiment, require, HOME
import runner
from dashboard import public


def episode(browser,task,level,gateway,folder,listener=lambda e:None,control=lambda:None):
    cfg=gateway.profile
    require(level in runner.GUARDS and task==runner.realize(runner.BASE[task["id"]],task["seed"],task["trial"]),
            "unapproved_task")
    require(gateway.ledger.experiment==gateway.identity["experiment_id"],"experiment")
    require(task["id"]==gateway.cell["task"] and level==gateway.cell["level"] and runner.digest(task)==gateway.cell["realization"],"scope")
    require(len(gateway.history)==0,"new_attempt_required")
    protocol=runner.digest((runner.ROOT/"qa5b/resolution/EXPERIMENTAL_PROTOCOL.md").read_bytes())
    meta=dict(**gateway.identity,attempt_id=folder.name,simulated=gateway.mock,mode=gateway.mode,provider=cfg["provider_label"],
              config_hash=cfg["hash"],integration_version="7B.3",scientific_protocol="2.3.0",
              protocol_digest=protocol,freeze_sha256=FREEZE,route_requested=cfg["provider"],
              reasoning_requested=cfg["reasoning"],approval=gateway.mode,trial_id=task["trial"])
    runner.publish(folder.parent/(folder.name+".config.json"),runner.encode(cfg))

    class Port:
        stream=None
        result=None
        error=None
        observation=None

        def notify(self,row):
            # Provider request IDs and parent decision IDs remain distinct.
            self.stream.send_native(row)

        def reserve(self,key,config):
            try:
                def state():
                    return runner.digest([browser.w,browser.frames,browser.obs,browser.page.content(),browser.page.evaluate("hit"),self.observation,key,config["decision"],browser.scorer.poll()])
                before=state()
                gateway.intact=lambda:state()==before and browser.scorer.poll()==None
                self.result=gateway.call(self.observation)
                if before!=state() or browser.scorer.poll()!=None:raise Blocked("decision context changed")
                gateway.release(self.result)
                return True
            except Blocked as exc:
                self.error=gateway.error=str(exc)
                self.stream.send("error_encountered",error_type="transport",code=self.error,retryable=False)
                return False

        def respond(self,obs):
            require(obs==self.observation,"changed_observation")
            return self.result["raw_action"]

        def settle(self,*args):
            # Admission and settlement already completed inside Gateway.call.
            pass

        def snapshot(self):
            return gateway.ledger.snapshot()

    port=Port()
    gateway.emit=port.notify

    class Recording(runner.Stream):
        def __init__(self,*args):
            super().__init__(*args)
            port.stream=self

        def send_native(self,row):
            if row["status"]=="reserved":
                return super().send("request_started",reservation_id=row["request_id"],
                    max_usd=row["estimate_max_usd"],input_bound=row["input_bound"],
                    output_bound=cfg["max_completion_tokens"],reasoning_bound=None,
                    route=cfg["provider"],payload_hash=row["request_hash"])
            return super().send("usage_recorded",reservation_id=row["request_id"],
                input_tokens=row.get("input_tokens"),output_tokens=row.get("output_tokens"),
                total_tokens=row.get("total_tokens"),reasoning_tokens=row.get("reasoning_tokens"),
                estimate_usd=row["estimate_max_usd"],billed_usd=row.get("confirmed_usd"),simulated_usd=row["simulated_usd"],
                billing_status=row["billing_status"],pricing_id=gateway.mode,provider_record=row)

        def send(self,event,**data):
            if event=="observation_generated":
                port.observation={k:data[k] for k in runner.CONTRACT["public"]}
            elif event in ("request_started","usage_recorded"):
                return None  # replace character proxies with the actual fixture settlement
            elif event=="response_received":
                data.update(response_id=port.result["response_id"],
                            inference_ms=gateway.history[-1]["latency_ms"],effective_reasoning=port.result.get("effective_reasoning"),
                            completion=port.result["completion"])
            elif event=="task_terminated" and port.error:
                data.update(cause="budget" if port.error=="pilot_budget" else "transport",censor_reason=port.error)
            elif event=="run_interrupted" and port.error:
                data.update(reason=port.error,pending_requests=[x["request_id"] for x in gateway.history
                            if x["billing_status"] in ("pending","uncertain")])
            sent=super().send(event,**data)
            if event in ("state_changed","objective_progress","usage_recorded","observation_generated"):
                import os
                self.f.flush()
                os.fsync(self.f.fileno())
            return sent

    # No global monkey-patch. Retain the exact action, guard, receipt, wait and scoring code.
    original=runner.episode
    invoke=types.FunctionType(original.__code__,dict(original.__globals__,
        Scripted=lambda unused:port,Stream=Recording),original.__name__,original.__defaults__)
    def observe(event):
        try:
            listener(public(event))
        except Exception:
            # A passive observer cannot decide the trajectory. Sealed replay is authoritative.
            return
    try:return invoke(browser,task,level,[cfg["hash"],task["id"],level,protocol],folder,
                  observe,meta,port,control)
    finally:
        if port.stream and not port.stream.f.closed:port.stream.f.close()


def recording(folder):
    events=runner.replay(folder)
    config=json.loads((folder.parent/(folder.name+".config.json")).read_bytes())
    require(config["hash"]==events[0]["config_hash"]==runner.digest(
        {k:v for k,v in config.items() if k!="hash"}),"config_digest")
    return [public(e) for e in events]




