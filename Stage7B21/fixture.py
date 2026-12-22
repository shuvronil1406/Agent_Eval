from test_unit import *
with TemporaryDirectory() as tmp:
    path=Path(tmp)
    bank=Bank(path/"fixture.sqlite")
    bank.start()
    if ROOT.name=="Stage7B2":
        with bank.tx() as db:db.execute("update unit72 set cursor=14")
    cell=CELLS[3]
    bank.begin(cell)
    s=Session(bank,Fake(),cell)
    def mutate(e):
        e.clear()
        e.update(visible_state="observer changed",history=["observer changed"])
    with port.runner.Browser() as b:
        out=port.episode(b,port.runner.TASKS[cell["task"]],cell["level"],s,path/"synthetic",mutate if ROOT.name=="Stage7B21" else lambda e:None)
    events=port.recording(path/"synthetic")
    keys="visible_state history payload_hash raw_action proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class objective_success cause".split()
    print(sha(encode([out,[{k:e[k] for k in keys if k in e} for e in events]])))
