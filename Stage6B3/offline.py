from control import *
import subprocess,re
def verify():
    identities()
    log=subprocess.run([sys.executable,"-B","test63.py"],cwd=ROOT,capture_output=True)
    names=re.findall(r"^(test_\w+) .*?\.\.\. ok",log.stderr.decode(),re.M)
    check(log.returncode==0 and len(names)==14,"regression")
    names63="control.py session.py wire.py provider.py port.py observer.py test63.py plan.json launch.py offline.py METADATA.json".split()
    return dict(passed=len(names),cases=names,baseline=83,expected_holds="assertions passed",baseline_command="python -B Stage6B22/verify.py",
      command="python -B Stage6B3/offline.py",files={n:sha((ROOT/n).read_bytes()) for n in names63})
if __name__=="__main__":
    evidence=verify()
    f=ROOT/"OFFLINE.json"
    if f.exists():check(evidence==json.loads(f.read_bytes()),"changed")
    else:f.write_text(json.dumps(evidence,indent=2))
    print("14 passed")

