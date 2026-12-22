"""Offline only. Keep the live runner immutable. Test immutable challenge names for a later authorization."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,secrets,os
def publish(folder,seq):
    token=secrets.token_hex(10)
    name=f"request-{seq:06d}-{token}"
    (folder/name).touch(exist_ok=False)
    return name
def accept(folder,expected):
    return (folder/("ack-"+expected)).is_file()
def test():
    with TemporaryDirectory() as t:
        p=Path(t)
        old=p/"challenge.json"
        temp=p/"challenge.tmp"
        old.write_text("old")
        temp.write_text("fresh")
        with old.open("rb") as reader:
            try:os.replace(temp,old);outcome="allowed"
            except OSError as e:outcome=type(e).__name__
        prior=publish(p,0)
        for i in range(1,101):
            with (p/prior).open("rb") as reader:
                new=publish(p,i)
                assert not accept(p,new)
                (p/("ack-"+new)).touch(exist_ok=False)
                assert accept(p,new)
                prior=new
        return dict(offline=True,replace_while_reading=outcome,immutable_handoffs=100,stale_ack_rejected=True,live_runner_changed=False)
if __name__=="__main__":
    result=test()
    print(result)
    Path(__file__).with_name("HANDOFF_TEST.json").write_text(json.dumps(result,indent=2))
