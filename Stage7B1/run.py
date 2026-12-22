from session import *
import subprocess
def baseline():
    check(scope()==CELLS,"scope")
    subprocess.run([sys.executable,"-B","Stage7A/verify.py"],cwd=ROOT.parent,check=True,stdout=subprocess.DEVNULL)
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
        history(db)
        check(db.execute("pragma integrity_check").fetchone()==("ok",),"ledger")
    return dict(head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip(),plan=PLAN,
        stage7a=sha((A/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes()),base=json.loads((A/"BASELINE_VERIFICATION.json").read_bytes())["identities"],
        csv=sha((A/"FIRST_BLOCK.csv").read_bytes()),cells=240,held_out_excluded=48,integration_paid_nano=166980)
def preflight(adapter,cell,limit):
    meta,room=adapter.metadata()
    endpoint,bound=route(cell,meta,room,limit)
    check(port.runner.TASKS[cell["task"]]["max_decisions"]==12 and 120*2000000==240000000,"unit")
    return dict(utc_epoch=meta["utc_epoch"],catalog=bound,route=endpoint,credit_key_effective_budget_sufficient=True,
        required_nano=limit,maximum_attempts=limit//2000000,price_age_seconds=time.time()-meta["utc_epoch"])
def unit(bank,adapter,folder):
    live=bank._scope=="actual"
    pre=dict(typical_usd="0.004840000",stress_usd="0.082200000",stress_admission_proxy="0.151664500",
             matched=preflight(adapter,CELLS[0],240000000))
    if live:save("PREFLIGHT.json",pre)
    bank.start()
    report=[]
    try:
        for cell in CELLS:
            pos=cell["order"]
            if pos in (1,6):
                pre[cell["config"]]=preflight(adapter,cell,120000000)
                if live:save("PREFLIGHT.json",pre)
            session=Session(bank,adapter,cell)
            path=folder/f"ep{pos:02}"
            with observer() as (url,listen), port.runner.Browser() as b:
                ui=b.browser.new_page()
                ui.goto(url)
                bank.begin(cell)
                start=time.monotonic()
                result=port.episode(b,port.runner.TASKS[cell["task"]],cell["level"],session,path,listen)
                duration=time.monotonic()-start
                events=port.recording(path)
                check(events[0]["position"]==pos and events[0]["task_hash"]==cell["realization"],"seal")
                bank.checkpoint(pos,(path/"seal").read_text(),result)
                ui.locator("pre").filter(has_text=events[-1]["event_type"]).wait_for(timeout=5000)
                display=ui.inner_text("pre")
                check(all(x in display for x in (session.mode,"position","observation_generated","task_terminated")),"dashboard")
                if not session.error:check(all(x in display for x in ("remaining_unit_admission","action_executed","objective_progress","usage_recorded")),"observer")
                ui.close()
                report.append(dict(position=pos,objective=result,events=len(events),seconds=duration,attempts=len(session.rows),dashboard=True,replay=True))
                if live:save("DASHBOARD_VALIDATION.json",report)
                print(pos,result,len(session.rows),flush=True)
                check(session.error is None and result is not None,session.error or "interrupted")
    finally:bank.finish()
    return report

def launch():
    check((PRIVATE/"approved").is_file() and not (PRIVATE/"consumed").exists(),"disabled")
    (PRIVATE/"consumed").open("x").close()
    (PRIVATE/"approved").unlink()
    reason="interrupted"
    try:
        proof=json.loads((ROOT/"REGRESSION_RESULTS.json").read_bytes())
        check(proof["failed"]==0 and all(sha((ROOT/n).read_bytes())==v for n,v in proof["files"].items()),"offline")
        check(baseline()==json.loads((ROOT/"BASELINE_VERIFICATION.json").read_bytes()),"base")
        check(json.loads((ROOT/"SCOPED_PLAN.json").read_bytes())["rows"]==CELLS,"scope")
        provider._active=True
        unit(Bank(),Wire(),PRIVATE)
        reason="position 10 completed"
    except Blocked as e:reason=str(e)
    except Exception as e:reason=type(e).__name__
    finally:
        provider._active=False
        save("STATUS.json",dict(reason=reason,live_enabled=False))
        print(reason)
if __name__=="__main__" and sys.argv[1:]==["--original-unit"]:launch()

