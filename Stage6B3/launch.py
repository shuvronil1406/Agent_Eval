"""Single original sequence only. Offline verification never invokes this entry point."""
from session import *
import subprocess
PRIVATE=ROOT/".private"
def live():
    identities()
    check(sha((ROOT.parent/"Stage6B22/INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())=="9c749441156a527cbc6322c3f5404018104e5e1bdf4a424c345df3fe4c69d92e","base")
    subprocess.run([sys.executable,"-B","Stage6B22/verify.py","--hashes"],cwd=ROOT.parent,check=True,stdout=subprocess.DEVNULL)
    seal63=json.loads((ROOT/"OFFLINE.json").read_bytes())
    check(seal63["passed"]==14 and seal63["baseline"]==83 and all(sha((ROOT/n).read_bytes())==v for n,v in seal63["files"].items()),"offline")
    check(len(sys.argv)==2 and sys.argv[1]=="--original-sequence" and (PRIVATE/"approved").is_file(),"disabled")
    bank=Bank()
    check(not PROJECT.exists(),"unexpected ledger since preflight")
    (PRIVATE/"consumed").open("x").close()
    (PRIVATE/"approved").unlink()
    provider._active=True
    started=False
    status={"dashboard":None,"replay":None,"outcome":None,"stop":"interrupted"}
    try:
        bank.start()
        started=True
        s=Session(bank,Wire())
        status.update(s.run(PRIVATE/"episode"))
    except Blocked as e:
        status["stop"]=str(e)
    except Exception as e:
        status["stop"]=type(e).__name__
    finally:
        provider._active=False
        if started:bank.finish()
        (ROOT/"RESULT.json").write_text(json.dumps(status,indent=2))
        print(status)
if __name__=="__main__":live()

