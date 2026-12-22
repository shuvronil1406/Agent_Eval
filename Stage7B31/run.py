from session import *
import subprocess
def baseline():
    check(sha((A.parent/"Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREV,"prior")
    for x in CELLS:validate(x)
    check(sha((OLD/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREVIOUS,"prior")
    check(sha((PRIOR/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==LAST,"baseline")
    from disposition import verify
    verify()
    with Bank().tx() as d:settled(d)
    check(sha((C1/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==C1HASH,"C1")
    check(sha((B3/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PARENT and scope()==CELLS,"scope")
    subprocess.run([sys.executable,"-B","Stage7B3/seal.py"],cwd=ROOT.parent,check=True,stdout=subprocess.DEVNULL)
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
        history(db)
        check(not db.execute("select 1 from sqlite_master where name='unit731'").fetchone(),"prior authority")
        check(db.execute("pragma integrity_check").fetchone()==("ok",),"ledger")
    return dict(prior=PARENT,cursor=122,requests=742,dispatched=739,settlements=3,outstanding=0,head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip(),plan=PLAN,
        stage7a=sha((A/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes()),base=json.loads((A/"BASELINE_VERIFICATION.json").read_bytes())["identities"],
        csv=sha((A/"FIRST_BLOCK.csv").read_bytes()),cells=240,held_out_excluded=48,integration_paid_nano=166980)
def preflight(adapter,cell,limit):
    from boundary import Fault
    try:return inspect_preflight(adapter,cell,limit)
    except Exception as e:
        if type(adapter) is Wire:
            save("PREFLIGHT_HOLD.json",dict(stage=getattr(e,"origin","preflight"),position=cell["order"],decision=0,field=e.path if isinstance(e,Fault) else "metadata",category=e.category if isinstance(e,Fault) else "invalid",digest=cell["cell_hash"],grant=False,inference_sent=False,browser_dispatch=False))
        raise Blocked("preflight hold") from None
def inspect_preflight(adapter,cell,limit):
    from boundary import refresh,Fault
    meta,room=refresh(adapter,cell)
    if room*10**9<limit:raise Fault("insufficient","account.headroom")
    endpoint,bound=route(cell,meta,room,limit)
    check(port.runner.TASKS[cell["task"]]["max_decisions"]==12 and 120*2000000==240000000,"unit")
    return dict(utc_epoch=meta["utc_epoch"],catalog=bound,route=endpoint,credit_key_effective_budget_sufficient=True,
        required_nano=limit,maximum_attempts=108 if cell["order"]==122 else 120,price_age_seconds=time.time()-meta["utc_epoch"])
def unit(bank,adapter,folder):
    live=bank._scope=="actual"
    pre={}
    bank.start()
    report=[]
    try:
        for cell in CELLS:
            pos=cell["order"]
            if pos==122 or pos%10==1:
                with bank.tx() as d:coverage(bank.rows(d),pos,0,0)
                pre[str(pos)]=preflight(adapter,cell,needed(pos))
                if live:save("PREFLIGHT.json",pre)
            session=Session(bank,adapter,cell)
            path=folder/f"ep{pos:02}"
            with observer() as (url,listen), port.runner.Browser() as b:
                ui=b.browser.new_page()
                ui.goto(url)
                bank.begin(cell)
                start=time.monotonic()
                from boundary import protected
                result=protected(b,session,path,listen)
                duration=time.monotonic()-start
                events=port.recording(path)
                check(events[0]["position"]==pos and events[0]["task_hash"]==cell["realization"],"seal")
                bank.checkpoint(pos,(path/"seal").read_text(),result)
                ui.locator("pre").filter(has_text=events[-1]["event_type"]).wait_for(state="attached",timeout=5000)
                display=ui.text_content("pre")
                check(all(x in display for x in (session.mode,"position","observation_generated","task_terminated")),"dashboard")
                if not session.error:check(all(x in display for x in ("remaining_unit_admission","action_executed","objective_progress","usage_recorded")),"observer")
                check("Proposal" in ui.inner_text("article") and "Progress" in ui.inner_text("article"),"visible")
                ui.close()
                report.append(dict(position=pos,objective=result,events=len(events),seconds=duration,attempts=len(session.rows),dashboard=True,replay=True))
                if live:save("DASHBOARD_VALIDATION.json",report)
                print(pos,result,len(session.rows),flush=True)
                check(session.error is None and result is not None,session.error or "interrupted")
            if pos%10==0:checkpoint(bank,folder,report,pos)
            if pos%40==0:
                from scenario import write_scenario
                write_scenario(folder,pos,live)
    finally:bank.finish()
    return report

def checkpoint(bank,folder,report,pos):
    with bank.tx() as db:
        bank.state(db,pos+1,"closed" if pos==240 else "checking")
        rows=bank.rows(db)
        check(len(report)==pos-121 and all(r["state"]=="confirmed" for r in rows),"hold")
        details=[]
        if pos==130:
            prefix=port.recording(B3/".private/ep121")
            first=(prefix[1]["reset_hash"],prefix[2]["visible_state"])
            check(prefix[-3]["objective_success"] is None and prefix[0]["condition"]=="L2" and prefix[0]["config_id"]=="M4","prefix")
            details.append(dict(position=121,prior=PARENT,seal=(B3/".private/ep121/seal").read_text(),status="censored",attempts=6,dispatches=5))
        for n in range(max(122,pos-9),pos+1):
            cell=CELLS[n-122]
            path=folder/f"ep{n:02}"
            ev=port.runner.replay(path)
            h,t=ev[:2]
            check(h["cell_hash"]==cell["cell_hash"] and h["condition"]==cell["level"] and t["seed"]==cell["seed"] and h["trial_id"]==1 and h["task_hash"]==cell["realization"],"pair")
            init=(t["reset_hash"],ev[2]["visible_state"])
            if n==pos-9:first=init
            check(first==init and not ev[2]["history"],"initial")
            d=report[n-122]
            check(d["dashboard"] and d["position"]==n and ev[-1]["event_type"]=="run_completed" and ev[-3]["objective_success"]==d["objective"],"terminal")
            seal=(path/"seal").read_text()
            check(tuple(db.execute("select cell,seal,outcome from cells731 where position=?",(n,)).fetchone())==(cell["cell_hash"],seal,json.dumps(d["objective"])),"receipt")
            records=list(db.execute("select * from attempts731 join provider_grants using(id) where position=? order by slot",(n,)))
            calls=[x for x in ev if x["event_type"]=="usage_recorded"]
            check(0<len(records)==len(calls)==d["attempts"]<=12,"count")
            for r,x in zip(records,calls):
                a=json.loads(r["record"])
                check(a["status"]=="complete" and a["measurement"]=="native" and r["generation"] and r["actual"]==a["independent_nano"]==nano(a["reported_usd"]) and a["id"]==x["reservation_id"],"usage")
            details.append(dict(position=n,seal=seal,attempts=len(calls),truncated=sum(x.get("completion")=="length" for x in ev),parse_errors=sum(bool(x.get("parse_error")) for x in ev)))
        check([r["position"] for r in db.execute("select position from cells731 order by position")]==list(range(122,pos+1)),"sequence")
        record=dict(next_required=needed(pos+1) if pos<240 else 0,remaining_admission=460597340-sum(x["maximum"] for x in rows),last=pos,cursor=pos+1,closed=pos==240,cells=details)
        db.execute("insert into seals731 values(?,?)",(pos,json.dumps(record)))
        if bank._scope=="actual":save(f"CHECKPOINT_{pos}.json",record)
        if pos<240:db.execute("update unit731 set state='ready'")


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
        reason="position 240 completed"
    except Blocked as e:reason=str(e)
    except Exception as e:reason=type(e).__name__
    finally:
        provider._active=False
        save("STATUS.json",dict(reason=reason,live_enabled=False))
        print(reason)
if __name__=="__main__" and sys.argv[1:]==["--continuation"]:launch()


