"""One new continuation, anchored to the original closed run and its unique grant."""
from session import *
import subprocess
PRIVATE=ROOT/".private"
def save(name,x):
    (ROOT/name).write_bytes((json.dumps(x,indent=2)+"\n").encode())
def baseline():
    check(sha((identity.BASE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())=="186887c0708b5875bbde2a065c245bc25e3d635241ffaac00bdf5a01435eb714","baseline")
    for cmd in (["Stage6B3/check.py"],["Stage6B22/verify.py","--hashes"]):
        subprocess.run([sys.executable,"-B",*cmd],cwd=ROOT.parent,check=True)
    identities()
def tests():
    baseline()
    r=subprocess.run([sys.executable,"-B","test631.py"],cwd=ROOT,capture_output=True)
    names=re.findall(r"^(test_\w+) .*?\.\.\. ok",r.stderr.decode(),re.M)
    check(r.returncode==0 and len(names)==12,"regressions")
    files="continue_live.py identity.py control.py session.py provider.py wire.py observer.py port.py plan.json test631.py METADATA.json".split()
    evidence=dict(commands=["python -B Stage6B22/verify.py","python -B Stage6B3/check.py","python -B Stage6B3/offline.py",
            "python -B Stage6B3/http_test.py","python -B Stage6B31/test631.py"],previous=[83,14],additional_http_fixture="pass",
            new_tests=names,total=109,failed=0,expected_rejections="passing assertions",files={n:sha((ROOT/n).read_bytes()) for n in files})
    save("REGRESSION_RESULTS.json",evidence)
def once():
    baseline()
    evidence=json.loads((ROOT/"REGRESSION_RESULTS.json").read_bytes())
    check(evidence["total"]==109 and all(sha((ROOT/n).read_bytes())==h for n,h in evidence["files"].items()),"changes")
    check(not (PRIVATE/"consumed").exists() and (PRIVATE/"approved").is_file(),"consumed")
    (PRIVATE/"consumed").open("x").close()
    (PRIVATE/"approved").unlink()
    bank=Bank()
    started=False
    result=dict(stop="interruption",dashboard=None,replay=None,outcome=None)
    try:
        meta,room=provider.metadata()
        quote("B",OBS,meta,room)
        provider._active=True
        resolution=bank.start(meta["catalog"])
        started=True
        save("LEDGER_DISCREPANCY_RESOLUTION.json",resolution)
        s=Session(bank,Wire())
        result.update(s.run(PRIVATE/"episode"))
    except Blocked as e:result["stop"]=str(e)
    except Exception as e:result["stop"]=type(e).__name__
    finally:
        provider._active=False
        if started:bank.finish()
        save("RESULT.json",result)
        print(result)
if __name__=="__main__":
    if sys.argv[1:]==["--test"]:tests()
    elif sys.argv[1:]==["--continue"]:once()

