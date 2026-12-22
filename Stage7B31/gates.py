from test_unit import *
from billing import poll
from forecast import forecast
def gates():
    from disposition import verify
    save("PRIOR_REFERENCE.json",verify())
    save("FORECAST.json",forecast())
    for j in [0,*range(4,119,5)]:
        data=[quote(c,OBS,*Fake().metadata())[0] for c in CELLS[j:j+5 if j else 4]]
        check(len(set(data))==1,"guardrail")
    remaining=460597340-needed(122)
    coverage([dict(maximum=remaining,actual=1)],122,0,0)
    try:coverage([dict(maximum=remaining+1,actual=1)],122,0,0)
    except Blocked:pass
    else:raise AssertionError()
    with TemporaryDirectory() as t:
        path=Path(t)/'fixture.sqlite'
        b=Bank(path);b.start()
        x=json.loads((C1/'LIVE_REQUEST_RECORDS.jsonl').read_bytes().splitlines()[0])
        g="gen-fixture"
        x.update(slot=1,generation_hash=sha(g.encode()))
        body=dict(id=g,model=x['model'],provider_name="DeepInfra",total_cost=x["reported_usd"],native_tokens_prompt=x['input_tokens'],native_tokens_completion=x['output_tokens'])
        from unittest.mock import Mock
        fetch=Mock(side_effect=[TimeoutError(),(200,body,0)])
        check(poll(b,x,g,fetch)==body,"poll")
        with b.tx() as d:check([r[0] for r in d.execute("select kind from outcomes731 order by n")]==['timeout','verified'],"delay")
        try:poll(Bank(path),x,g,fetch)
        except Blocked:pass
        else:raise AssertionError()
        check(fetch.call_count==2,"duplicate")
        from review import append
        from window import poll as review_poll
        with b.tx() as d:
            r={"id":"synthetic"}
            for _ in range(2):append(d,r,{"charge":164440})
            check(d.execute("select count(*) from settlement731").fetchone()[0]==1,"duplicate")
            try:append(d,r,{"charge":1})
            except Blocked:pass
            else:raise AssertionError()
        x["slot"]=440
        disputed=dict(body,total_cost=".003")
        review_poll(b,x,g,Mock(side_effect=[(404,{},0),(200,disputed,0)]))
        with b.tx() as d:check([r[0] for r in d.execute("select kind from outcomes731review order by n")]==['pending','mismatch'],"evidence")
        b.finish()
    return dict(parity_groups=24,dispute=True,pending=True,duplicate=True,carry=True,exhaustion=True,delayed=True,replay_rejected=True)
