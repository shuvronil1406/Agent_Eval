"""Run only the frozen verifier against an isolated checkout of the historical commit."""
from pathlib import Path
import hashlib, subprocess, sys, tempfile

BASE = "2951ebecda47a47916ec9a06650a6ed9455b1752"
ROOT = Path(__file__).resolve().parents[1]
def run(*args):
    subprocess.run(args, check=True)

if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ae-history-") as t:
        checkout = Path(t)/"source"
        exact = Path(t)/"restored"
        run("git","clone","--quiet","--local","--no-hardlinks","--no-checkout",str(ROOT),str(checkout))
        run("git","-C",str(checkout),"checkout","--quiet","--detach",BASE)
        script = Path("Benchmark_V2/reproducibility/restore.py")
        run(sys.executable,"-B",checkout/script,"--output",exact)
        run(sys.executable,"-B",exact/script,"--exact")
        manifest = exact/"Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json"
        if hashlib.sha256(manifest.read_bytes()).hexdigest() != "18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b":
            raise SystemExit("Unexpected freeze")
        run(sys.executable,"-B","-O",exact/"Benchmark_V2/qa5b/resolution/freeze.py")
        print("Historical checkpoint verified without changing the source checkout.")
