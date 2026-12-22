"""Offline verification. --record deliberately rebuilds the Stage 6A inventory."""
import hashlib
import json
import os
import pathlib
import subprocess
import sys

os.environ.pop("OPENROUTER_API_KEY",None)
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
V2=ROOT/"Benchmark_V2"
BASE="2951ebecda47a47916ec9a06650a6ed9455b1752"
EXPECTED="18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b"
FILES="""accepted-6A.1.0.zip provider_auth.py test_boundary.py REMEDIATION.md ../.gitattributes ../.gitignore .gitattributes .gitignore .env.example console.py transport.py gateway.py pipeline.py
panel.html test_offline.py validate.py MODEL_REGISTRY_SCHEMA.json PROVIDER_USAGE_SCHEMA.json
CANDIDATE_MODEL_CONFIGURATIONS.json CREDENTIAL_SETUP.md OPENROUTER_INTEGRATION_SPEC.md
LIVE_FINANCIAL_ENFORCEMENT.md TRANSPORT_VALIDATION_REPORT.md STAGE_6B_LIVE_VERIFICATION_PLAN.md
PROJECT_STATUS.md VALIDATION_EVIDENCE.json tests.log""".split()
INDEX=HERE/"INTEGRATION_SOURCE_MANIFEST.json"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory():
    return dict(integration="6A.1.1",base=BASE,freeze_sha256=EXPECTED,
                files={(HERE/f).resolve().relative_to(ROOT).as_posix():sha(HERE/f) for f in FILES})


def write(p,data):
    p.write_bytes((json.dumps(data,indent=2,sort_keys=True)+"\n").encode())


def run(folder,*args):
    result=subprocess.run(args,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if result.returncode:
        sys.exit("Verification failed for "+str(args[1:])+". Run the individual check for diagnostics.")
    return result.stdout.decode("utf8").replace("\r\n","\n")


if __name__=="__main__":
    if sys.argv[1:] not in ([],["--record"]):
        sys.exit("Use --record only to regenerate evidence")
    record=bool(sys.argv[1:])
    if sha(V2/"BENCHMARK_FREEZE_MANIFEST.json")!=EXPECTED:
        sys.exit("Freeze mismatch")
    if not record and inventory()!=json.loads(INDEX.read_bytes()):
        sys.exit("Integration inventory mismatch")
    run(ROOT,"git","diff","--exit-code","--quiet",BASE,"--",".",":(exclude)Stage6A",":(exclude).gitignore")
    evidence={"freeze_sha256":EXPECTED,"paid_requests":0,"mode":"offline","checks":{}}
    for name,args in [("historical",["reproducibility/restore.py","--exact"]),
                      ("freeze",["-O","qa5b/resolution/freeze.py"]),
                      ("archives",["audit_runs.py"]),("integration",["-m","unittest","-v","test_offline","test_boundary"])]:
        output=run(HERE if name=="integration" else V2,sys.executable,"-B","-X","utf8",*args)
        evidence["checks"][name]=dict(command=args,passed=True)
        if name=="integration":
            tests=[x.split()[0] for x in output.splitlines() if x.startswith("test_") and x.endswith("... ok")]
            if len(tests)<28 or not output.strip().endswith("OK"):sys.exit("Incomplete test suite")
            evidence["tests"]=tests
            if record:(HERE/"tests.log").write_bytes(output.encode())
        else:
            evidence["checks"][name]["output_sha256"]=hashlib.sha256(output.encode()).hexdigest()
        print(name,"passed",flush=True)
    if record:
        write(HERE/"VALIDATION_EVIDENCE.json",evidence)
        write(INDEX,inventory())
    if inventory()!=json.loads(INDEX.read_bytes()):sys.exit("Inventory changed")
    print(len(FILES),"files verified. Manifest SHA-256",sha(INDEX))
