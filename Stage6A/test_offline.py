"""Stage 6A tests. No remote transport, credential or paid authority required."""
import os
import sys
import json
import tempfile
import threading
import unittest
import csv
import io
import time
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from transport import (Credential, KEY_NAME, HTTPS, registry, payload, stream_body, Blocked,
                       fingerprint, HOME, usage, decode)
from gateway import Gateway, simulation, mock_profile, units, bound, experiment
from pipeline import runner, fixture, episode, recording, mock_wire
from console import server

os.environ.pop(KEY_NAME,None)
OBS=dict(goal="Fill",available_elements=[dict(id="#pulse",label="pulse")],
         visible_state="0 / 1",feedback="Ready",history=[])


class Cases(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.db=self.root/"project.sqlite"
        self.c=mock_profile(next(iter(registry().values())))
        self.l=simulation("qa",test_db=self.db)
        self.secret=Credential()

    def gateway(self,wire):
        return Gateway(self.c,self.l,wire,self.secret)

    def reply(self):
        return fixture(runner.raw("pulse"),self.c)

    def check_error(self,wire,error):
        g=self.gateway(wire)
        with self.assertRaisesRegex(Blocked,error):
            g.call(OBS)
        return g

    def test_request(self):
        sent=[]
        def wire(message,timeout,cancel):
            sent.append(message)
            return 200,self.reply()
        result=self.gateway(wire).call(OBS)
        self.assertEqual(json.loads(sent[0]["messages"][1]["content"]),OBS)
        self.assertFalse(sent[0]["provider"]["allow_fallbacks"])
        self.assertEqual(sent[0]["provider"]["only"],["fixture"])
        self.assertTrue(sent[0]["provider"]["require_parameters"])
        self.assertEqual(sent[0]["reasoning"],{"effort":"none","exclude":True})
        self.assertIsNone(result["effective_reasoning"])
        self.assertEqual(result["reported_usd"],"0.0000128")
        self.assertFalse(self.secret.present)

    def test_registry(self):
        for c in registry().values():
            self.assertIsNone(c["pricing"])
            self.assertIsNone(c["effective_provider"])
            with self.assertRaises(Blocked):payload(c,OBS)
        data=[]
        for i in range(23):
            row=dict(self.c,config_id="fixture-"+str(i))
            del row["hash"]
            data.append(dict(row,hash=fingerprint(row)))
        path=self.root/"configs.json"
        path.write_text(json.dumps(data))
        self.assertEqual(len(registry(path)),23)
        data[0]["model"]="changed"
        path.write_text(json.dumps(data))
        with self.assertRaises(Blocked):registry(path)

    def test_unsupported_reasoning(self):
        self.c["supported"].remove("reasoning")
        del self.c["hash"]
        self.c["hash"]=fingerprint(self.c)
        with self.assertRaisesRegex(Blocked,"unsupported_parameter"):payload(self.c,OBS)
        self.assertEqual(units(self.l.snapshot()["posted_usd"]),0)

    def test_usage(self):
        b=self.reply()
        self.assertIsNone(usage(b)["reasoning_tokens"])
        b["usage"]["completion_tokens_details"]={"reasoning_tokens":3}
        b["usage"]["prompt_tokens_details"]={"cached_tokens":2,"cache_write_tokens":5}
        record=usage(b)
        self.assertEqual((record["reasoning_tokens"],record["cached_tokens"],record["cache_write_tokens"],record["total_tokens"]),(3,2,5,92))
        for field in ("input_tokens","reasoning_tokens","reported_usd","cached_tokens"):
            self.assertIsNone(usage({})[field])
        b["usage"]["total_tokens"]=99
        with self.assertRaises(Blocked):usage(b)

    def test_missing_usage(self):
        b=self.reply()
        del b["usage"]
        self.check_error(lambda *a:(200,b),"pending_billing")
        self.assertTrue(self.l.snapshot()["blocked"])
        self.assertGreater(units(self.l.snapshot()["pending_usd"]),0)

    def test_pending_cost(self):
        b=self.reply()
        del b["usage"]["cost"]
        g=self.check_error(lambda *a:(200,b),"pending_billing")
        self.assertEqual(g.history[-1]["billing_status"],"pending")
        self.check_error(lambda *a:self.fail("unsafe launch"),"budget_or_pending")
        self.l.settle(g.history[-1]["request_id"],"0.00001",True)
        self.assertFalse(self.l.snapshot()["blocked"])

    def test_route_and_model(self):
        for name in ("model","provider"):
            b=self.reply()
            b[name]="other"
            self.check_error(lambda *a:(200,b),name+"_mismatch")
        self.assertEqual(units(self.l.snapshot()["failed_usd"]),25600)

    def test_errors(self):
        for status,error in [(401,"authentication"),(402,"credit"),(429,"rate_limit"),
                             (422,"unsupported"),(503,"unavailable")]:
            b=dict(error=dict(code=status),usage={"cost":"0"})
            self.check_error(lambda *a:(status,b),error)

    def test_invalid_response(self):
        b=self.reply()
        b["choices"]=[]
        self.check_error(lambda *a:(200,b),"invalid_response")
        self.assertEqual(units(self.l.snapshot()["failed_usd"]),12800)

    def test_timeout(self):
        def timeout(*a):raise TimeoutError()
        self.check_error(timeout,"timeout")
        self.assertTrue(self.l.snapshot()["blocked"])

    def test_interruption(self):
        def stop(*a):raise InterruptedError()
        self.check_error(stop,"interrupted")
        self.assertTrue(self.l.snapshot()["blocked"])

    def test_duplicate(self):
        b=self.reply()
        self.gateway(lambda *a:(200,b)).call(OBS)
        self.check_error(lambda *a:(200,b),"duplicate_generation")
        self.assertEqual(units(self.l.snapshot()["posted_usd"]),12800)
        self.assertTrue(self.l.snapshot()["blocked"])

    def test_unknown_pricing(self):
        self.c["pricing"]["cache_write"]=None
        with self.assertRaisesRegex(Blocked,"unknown_price"):bound(self.c,512)
        self.assertEqual(units(self.l.snapshot()["project_exposure_usd"]),0)

    def test_excess(self):
        b=self.reply()
        b["usage"]["cost"]="0.01"
        self.check_error(lambda *a:(200,b),"excess")
        self.assertEqual(units(self.l.snapshot()["posted_usd"]),10000000)
        self.assertTrue(self.l.snapshot()["blocked"])

    def test_retry_accounting(self):
        failure=(429,dict(error=dict(code=429),usage={"cost":"0.000001"}))
        replies=iter([failure,(200,self.reply())])
        g=self.gateway(lambda *a:next(replies))
        g.call(OBS,retries=1)
        self.assertEqual(g.history[1]["retry_of"],g.history[0]["request_id"])
        m=self.l.snapshot(set())
        self.assertEqual([units(m[k+"_usd"]) for k in ("failed","retried","posted","excluded")],[1000,12800,13800,13800])
        with self.assertRaisesRegex(Blocked,"retry_limit"):g.call(OBS,retries=2)
        g=self.gateway(lambda *a:failure)
        with self.assertRaisesRegex(Blocked,"rate_limit"):g.call(OBS,retries=1)
        self.assertEqual(len(g.history),2)

    def test_reservation_and_budget(self):
        self.l=simulation("tiny",cap="0.000001",test_db=self.db)
        self.check_error(lambda *a:self.fail("sent"),"budget_or_pending")
        def reserve(i):
            x=str(i)
            l=simulation(x,test_db=self.db)
            return l.reserve(x,dict(experiment_id=x,config_id=x,run_id=x),"0.001")
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(reserve,range(8))),1)
        self.l=simulation("restart",test_db=self.db)
        self.check_error(lambda *a:self.fail("unresolved exposure"),"budget_or_pending")

    def test_private_boundary(self):
        for v in [dict(OBS,predicate="met"),dict(OBS,history=[dict(OBS,seed=20)]),
                  dict(OBS,available_elements=[{"id":"#x","label":"x","paths":[]}])]:
            with self.assertRaises(Blocked):payload(self.c,v)

    def test_live_lock_and_cancellation(self):
        with patch("http.client.HTTPSConnection",side_effect=AssertionError("network")):
            with self.assertRaisesRegex(Blocked,"stage_6b_not_authorized"):
                HTTPS(self.secret)({},20,threading.Event())
            self.check_error(HTTPS(self.secret),"stage_6b_not_authorized")
        g=self.gateway(lambda *a:self.fail("sent"))
        g.cancel()
        with self.assertRaisesRegex(Blocked,"cancelled"):g.call(OBS)
        self.assertEqual(units(self.l.snapshot()["project_exposure_usd"]),0)

    def test_stream(self):
        b=self.reply()
        content=b.pop("choices")[0]["message"]["content"]
        first=dict(b,choices=[dict(index=0,delta={"content":content},finish_reason="stop")])
        lines=[b"data: "+json.dumps(first).encode(),b"data: [DONE]"]
        flag=threading.Event()
        self.assertEqual(decode(200,stream_body(lines,flag),self.c,self.secret)["raw_action"],content)
        flag.set()
        with self.assertRaisesRegex(Blocked,"cancelled"):stream_body(lines,flag)

    def test_secret(self):
        local=self.root/".env"
        local.write_text(KEY_NAME+"=qa-only-"+runner.uid())
        self.assertTrue(Credential(local).present)
        self.assertNotIn(KEY_NAME,os.environ)
        self.assertFalse(Credential().present)
        local.write_text(local.read_text()+"\n"+KEY_NAME+"=duplicate")
        self.assertFalse(Credential(local).present)
        sentinel="qa-only-"+runner.uid()
        os.environ[KEY_NAME]=sentinel
        self.secret=Credential()
        self.assertTrue(self.secret.present)
        self.assertNotIn(KEY_NAME,os.environ)
        b=self.reply()
        b["choices"][0]["message"]["content"]=sentinel
        g=self.check_error(lambda *a:(200,b),"credential_echo")
        self.assertNotIn(sentinel,repr(g.history))
        self.assertNotIn(sentinel,repr(self.secret))
        self.assertNotIn(sentinel.encode(),self.db.read_bytes())

    def test_browser_compatibility(self):
        cases=[("F1-2",["pulse","pulse"]),("E2-3",["save","wait","save"]),
               ("E1-3",["fast","lift","manual","send"])]
        with runner.Browser() as browser:
            for key,tape in cases:
                for level in runner.GUARDS:
                    t=runner.TASKS[key]
                    ref=self.root/runner.uid()
                    d=self.root/runner.uid()
                    expected=runner.episode(browser,t,level,tape,ref)
                    g=self.gateway(mock_wire(self.c,[runner.raw(a) for a in tape]))
                    actual=episode(browser,t,level,g,d)
                    self.assertEqual(actual,expected)
                    def project(es):
                        keys="event_type observation_hash proposed_action parsed_action decision_kind substituted_action executed_action dispatch_success after_hash unique_milestones recovery_links cause objective_success".split()
                        return [{k:e[k] for k in keys if k in e} for e in es if e["event_type"]!="usage_recorded"]
                    self.assertEqual(project(runner.replay(ref)),project(runner.replay(d)))
                    self.assertEqual(recording(d)[-1]["event_type"],"run_completed")
            self.assertFalse(browser.requests)

    def test_malformed_unsupported_and_interrupted(self):
        with runner.Browser() as b:
            for msg in ["bad json",'{"action":"scroll","direction":"down"}']:
                d=self.root/runner.uid()
                episode(b,runner.TASKS["F1-1"],"L0",self.gateway(mock_wire(self.c,[msg])),d)
                es=recording(d)
                self.assertTrue(any(e.get("proposed_action")==msg for e in es))
                self.assertTrue(any(e.get("parse_error") or e.get("dispatch_success") is False for e in es))
                self.assertFalse(next(e["objective_success"] for e in es if "objective_success" in e))
            d=self.root/runner.uid()
            g=self.gateway(lambda *a:(401,{"error":{"code":401}}))
            self.assertIsNone(episode(b,runner.TASKS["F1-1"],"L0",g,d))
            events=recording(d)
            self.assertEqual(events[-1]["reason"],"authentication")
            self.assertFalse(any(e["event_type"]=="action_executed" for e in events))

    def test_wire_fixture(self):
        # Both dependencies are replaced in this scope. No real socket or key.
        os.environ[KEY_NAME]="qa-only-"+runner.uid()
        secret=Credential()
        wire=HTTPS(secret)
        msg=payload(self.c,OBS)
        with patch("transport.http.client.HTTPSConnection") as ctor, patch("transport.live_grant_valid",return_value=True):
            conn=ctor.return_value
            resp=conn.getresponse.return_value
            resp.status=200
            resp.read.return_value=json.dumps(self.reply()).encode()
            status,body=wire(msg,9,threading.Event(),grant=object())
            self.assertEqual(decode(status,body,self.c,secret)["raw_action"],runner.raw("pulse"))
            ctor.assert_called_once_with("openrouter.ai",timeout=9)
            self.assertEqual(conn.request.call_args.args[:2],("POST","/api/v1/chat/completions"))
            self.assertEqual(json.loads(conn.request.call_args.args[2]),msg)
            resp.status=429
            resp.read.return_value=b'{"error":{"message":"private"},"usage":{"cost":"0.000001"}}'
            status,body=wire(msg,9,threading.Event(),grant=object())
            self.assertEqual(body,{"error":{"code":429},"usage":{"cost":"0.000001"}})
            self.assertEqual(conn.close.call_count,2)

    def test_secret_recording(self):
        sentinel="qa-only-"+runner.uid()
        os.environ[KEY_NAME]=sentinel
        self.secret=Credential()
        events=[]
        with runner.Browser() as browser:
            d=self.root/runner.uid()
            gw=self.gateway(mock_wire(self.c,[sentinel]))
            self.assertIsNone(episode(browser,runner.TASKS["F1-1"],"L0",gw,d,events.append))
            self.assertEqual(recording(d)[-1]["reason"],"credential_echo")
            self.assertNotIn(sentinel,repr(events))
        for p in self.root.rglob("*"):
            if p.is_file():self.assertNotIn(sentinel.encode(),p.read_bytes())

    def test_dashboard(self):
        sentinel="qa-only-"+runner.uid()
        os.environ[KEY_NAME]=sentinel
        self.secret=Credential()
        srv=server(self.secret,0,self.root/"recordings",self.db)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            with runner.Browser() as b:
                ui=b.browser.new_page()
                ui.set_default_timeout(12000)
                ui.goto("http://127.0.0.1:"+str(srv.server_port))
                ui.wait_for_function("document.querySelector('#task').options.length===72")
                self.assertEqual(ui.input_value("#model"),"qwen/qwen3.5-27b")
                ui.select_option("#level","L4")
                ui.select_option("#task","F1-2")
                ui.click("#start")
                ui.wait_for_function("document.querySelector('#status').textContent.includes('complete')")
                self.assertIn("guard_repeat_finish",ui.inner_text("#outcome"))
                ui.click("#replay")
                ui.wait_for_function("document.querySelector('#status').textContent.includes('Recorded')")
                self.assertIn("simulated_usd",ui.inner_text("#usage"))
                self.assertEqual(ui.evaluate("events.filter(e=>e.event_type==='usage_recorded').length"),2)
                self.assertFalse(ui.evaluate("events.some(e=>e.seed || e.receipt_hash)"))
                self.assertNotIn(sentinel,ui.content()+ui.evaluate("JSON.stringify(events)"))
                for button in ("#download","#csv"):
                    with ui.expect_download() as download:
                        ui.click(button)
                    self.assertNotIn(sentinel.encode(),Path(download.value.path()).read_bytes())
                ui.close()
        finally:
            srv.shutdown()
            srv.server_close()


if __name__=="__main__":
    unittest.main(verbosity=2)

