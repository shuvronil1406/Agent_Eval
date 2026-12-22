from session import *
import subprocess
def baseline():
    check(sha((A.parent/"Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREV,"prior")
    for x in CELLS:validate(x)
    check(sha((OLD/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREVIOUS,"prior")
    check(sha((PRIOR/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==LAST,"baseline")
    from disposition import verify
    verify()
    with Bank().tx() as d:handoff(d)
    check(sha((C1/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==C1HASH,"C1")
    check(sha((B3/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PARENT and scope()==CELLS,"scope")
    check(sha((B31/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==HANDOFF,"parent")
    for f,h in json.loads((B31/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())["files"].items():check(sha((B31/f).read_bytes())==h,"dependency")
    check(sha((PC/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PCSHA,"PC")
    for f,h in json.loads((PC/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())["files"].items():check(sha((PC/f).read_bytes())==h,"PC dependency")
    check(sha((PF/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PFSHA,"PF")
    inv=json.loads((PF/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())["files"]
    check(len(inv)==63 and all(sha((PF/f).read_bytes())==h for f,h in inv.items()),"PF artifacts")
    check(sha((R149/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==LINK,"R149")
    inv=json.loads((R149/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())["files"]
    check(len(inv)==75 and all(sha((R149/f).read_bytes())==h for f,h in inv.items()),"149 artifacts")
    subprocess.run(["git","diff","--quiet","HEAD"],cwd=ROOT,check=True)
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
        history(db)
        check(not db.execute("select 1 from sqlite_master where name='unitr164'").fetchone(),"prior authority")
        check(db.execute("pragma integrity_check").fetchone()==("ok",),"ledger")
    return dict(prior=LINK,cursor=164,requests=1037,dispatched=1032,settlements=3,outstanding=HELD,head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip(),plan=PLAN,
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
    if room*10**9<limit+HELD+getattr(adapter,"holds",0):raise Fault("insufficient","account.headroom")
    endpoint,bound=route(cell,meta,room,limit)
    check(port.runner.TASKS[cell["task"]]["max_decisions"]==12 and 120*2000000==240000000,"unit")
    return dict(utc_epoch=meta["utc_epoch"],catalog=bound,route=endpoint,credit_key_effective_budget_sufficient=True,
        required_nano=limit,maximum_attempts=84 if cell["order"]==164 else 120,price_age_seconds=time.time()-meta["utc_epoch"])
def can_continue(row,prior):
    return bool(row.get("bounded_rate") and len(prior)<2 and (not prior or row["position"]-prior[-1]>=10))
def unit(bank,adapter,folder):
    live=bank._scope=="actual"
    pre={}
    rejects=[]
    adapter.spacing=30
    adapter.holds=0
    bank.start()
    report=[]
    try:
        for cell in CELLS:
            pos=cell["order"]
            if pos==164 or pos%10==1:
                with bank.tx() as d:coverage(bank.rows(d),pos,0,0)
                pre[str(pos)]=preflight(adapter,cell,needed(pos))
                if live:save("PREFLIGHT.json",pre)
            if live:provider.watch.pulse("episode",pos)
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
                recovered=bool(session.error=="http rejection" and result is None and session.rows and can_continue(session.rows[-1],rejects))
                bank.checkpoint(pos,(path/"seal").read_text(),result,recovered)
                ui.locator("pre").filter(has_text=events[-1]["event_type"]).wait_for(state="attached",timeout=5000)
                display=ui.text_content("pre")
                check(all(x in display for x in (session.mode,"position","observation_generated","task_terminated")),"dashboard")
                if not session.error:check(all(x in display for x in ("remaining_unit_admission","action_executed","objective_progress","usage_recorded")),"observer")
                check("Proposal" in ui.inner_text("article") and "Progress" in ui.inner_text("article"),"visible")
                ui.close()
                report.append(dict(position=pos,objective=result,events=len(events),seconds=duration,attempts=len(session.rows),dashboard=True,replay=True))
                if live:save("DASHBOARD_VALIDATION.json",report)
                print(pos,result,len(session.rows),flush=True)
                check(recovered or (session.error is None and result is not None),session.error or "interrupted")
            if recovered and pos<240:
                rejects.append(pos)
                adapter.spacing*=2
                adapter.holds+=session.rows[-1]["maximum"]
                (provider.watch.wait if live else time.sleep)(session.rows[-1]["retry_after_seconds"])
                preflight(adapter,CELLS[pos-163],needed(pos+1))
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
        check(len(report)==pos-163 and all(safe(r) for r in rows),"hold")
        details=[]
        if pos==170:
            for old in range(161,164):
                origin=R149
                e=port.recording(origin/".private"/f"ep{old}")
                if old==161:first=(e[1]["reset_hash"],e[2]["visible_state"])
                check((e[-3]["objective_success"] is None)==(old==163) and (e[1]["reset_hash"],e[2]["visible_state"])==first,"carry")
                details.append(dict(position=old,prior=LINK,seal=(origin/".private"/f"ep{old}/seal").read_text(),status="censored" if old==163 else "complete",attempts=sum(x["event_type"]=="request_started" for x in e)))
        for n in range(max(164,pos-9),pos+1):
            cell=CELLS[n-164]
            path=folder/f"ep{n:02}"
            ev=port.runner.replay(path)
            h,t=ev[:2]
            check(h["cell_hash"]==cell["cell_hash"] and h["condition"]==cell["level"] and t["seed"]==cell["seed"] and h["trial_id"]==1 and h["task_hash"]==cell["realization"],"pair")
            init=(t["reset_hash"],ev[2]["visible_state"])
            if n==pos-9:first=init
            check(first==init and not ev[2]["history"],"initial")
            d=report[n-164]
            check(d["dashboard"] and d["position"]==n and ev[-1]["event_type"]=="run_completed" and ev[-3]["objective_success"]==d["objective"],"terminal")
            seal=(path/"seal").read_text()
            check(tuple(db.execute("select cell,seal,outcome from cellsr164 where position=?",(n,)).fetchone())==(cell["cell_hash"],seal,json.dumps(d["objective"])),"receipt")
            records=list(db.execute("select * from attemptsr164 join provider_grants using(id) where position=? order by slot",(n,)))
            calls=[x for x in ev if x["event_type"]=="usage_recorded"]
            check(0<len(records)==len(calls)==d["attempts"]<=12,"count")
            for r,x in zip(records,calls):
                a=json.loads(r["record"])
                if a.get("bounded_rate"):
                    check(d["objective"] is None and r["actual"] is None and a["http"]==429 and a["id"]==x["reservation_id"] and r["slot"]==records[-1]["slot"],"held")
                    continue
                check(a["status"] in ("complete","reconciled_rejection") and a["measurement"]=="native" and r["generation"] and r["actual"]==a["independent_nano"]==nano(a["reported_usd"]) and a["id"]==x["reservation_id"],"usage")
            details.append(dict(position=n,status="censored" if d["objective"] is None else "complete",seal=seal,attempts=len(calls),truncated=sum(x.get("completion")=="length" for x in ev),parse_errors=sum(bool(x.get("parse_error")) for x in ev)))
        check([r["position"] for r in db.execute("select position from cellsr164 order by position")]==list(range(164,pos+1)),"sequence")
        record=dict(next_required=needed(pos+1) if pos<240 else 0,available_nano=AVAILABLE-exposure(rows),last=pos,cursor=pos+1,closed=pos==240,cells=details)
        db.execute("insert into sealsr164 values(?,?)",(pos,json.dumps(record)))
        if bank._scope=="actual":save(f"CHECKPOINT_{pos}.json",record)
        if pos<240:db.execute("update unitr164 set state='ready'")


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
        provider.watch.check()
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


