from test_unit import *
with TemporaryDirectory() as tmp,port.runner.Browser() as b:
    path=Path(tmp)
    bank=Bank(path/"fixture.sqlite")
    bank.start()
    if ROOT.name=="Stage7B22":
        with bank.tx() as d:d.execute("update unit722 set cursor=26")
    if ROOT.name=="Stage7B31":
        with bank.tx() as d:d.execute("update unit731 set cursor=129")
    c=CELLS[7 if ROOT.name=="Stage7B31" else 0]
    bank.begin(c)
    s=Session(bank,Fake(),c)
    with observer() as (url,listen):
        ui=b.browser.new_page()
        if len(sys.argv)>1:ui.goto(url)
        result=port.episode(b,port.runner.TASKS[c["task"]],c["level"],s,path/"fixture",listen if len(sys.argv)>1 else lambda e:None)
        if len(sys.argv)>1:ui.locator("pre").filter(has_text="run_completed").wait_for(state="attached",timeout=5000)
        ui.close()
    fields="visible_state history payload_hash raw_action proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class objective_success cause".split()
    print(sha(encode([result,[{k:e[k] for k in fields if k in e} for e in port.recording(path/"fixture")]])))
