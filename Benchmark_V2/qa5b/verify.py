"""Run from Benchmark_V2. Use the stored discovery logs for pre-change results."""
import sys,subprocess
from pathlib import Path
q=Path(__file__).resolve().parent
checks={'science':'qa5b/science.py confirmation','ui':'qa5b/browser_qa.py 842001','ops':'-O qa5b/operations.py',
        'protocol':'-O spec/validate.py','legacy':'-O audit_runs.py','regress':'regression.py','integration-final':'integration.py','batches':'checks.py FBCAED','originals':'lab.py verify'}
checks.update(recovery='qa5b/recovery.py',observer='qa5b/browser_qa.py 953001',ops2=checks['ops'],regress2=checks['regress'],integration2=checks['integration-final'])
checks.update(final_metric='qa5b/recovery.py',open_loop='qa5b/challenge.py',final_ui='qa5b/browser_qa.py 1064001',final_ops=checks['ops'],final_regression=checks['regress'],final_integration=checks['integration-final'])
for test in sys.argv[1:]:
    with (q/(test+'.log')).open('wb') as stream:
        result=subprocess.run([sys.executable,'-B','-X','utf8',*checks[test].split()],cwd=q.parent,stdout=stream,stderr=subprocess.STDOUT)
    print(test,result.returncode,flush=True)
    if result.returncode:sys.exit(result.returncode)

