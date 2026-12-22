# Offline reproduction

Use a full clone of main on a local filesystem, preferably at a short path such as C:\work\ae. The verified environment is Windows PowerShell, Git and CPython 3.11. Run from the repository root. The HTML reading path and the first check need no provider, account or key.

```powershell
python -B handover/verify.py
```

The command checks byte digests for published stage and principal artifacts, links, 720 schedule keys, trace references, split sizes, null endpoints, metric totals, length stops and unconditional transition counts. Expect 665 scored, 55 interrupted and 3,653 requests. It does not contact a provider. See [provenance](PROVENANCE.md) for exclusions. Check [the original report inventory](../PrincipalResults/qwen3.5-35b-a3b/SHA256.json) directly with a SHA-256 tool if Python is unavailable.

## Optional browser and freeze checks

Use the original offline dependency pins in [requirements-offline.txt](../Benchmark_V2/requirements-offline.txt). For a disconnected machine, obtain compatible wheels including transitive dependencies and the Playwright-pinned Chromium browser cache on a separate installation machine. Store them outside the checkout. The example paths below are relative to the repository root. Use existing installations if already available.

```powershell
python -m venv ..\ae-env
..\ae-env\Scripts\python.exe -m pip install --no-index --find-links ..\wheels -r Benchmark_V2\requirements-offline.txt
$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path ..\pw-browsers).Path
..\ae-env\Scripts\python.exe -B handover/verify.py --browser
..\ae-env\Scripts\python.exe -B handover/history.py
```

The browser check opens the local HTML offline, selects a schedule row, verifies two consecutive replay frames and tests width at 390 and 1366 pixels. To read manually, open [REPORT.html](../PrincipalResults/qwen3.5-35b-a3b/REPORT.html) in a browser and select an episode. No web server or extensions are required. A missing Chromium executable means the matching browser cache is unavailable. That does not affect the standard-library check.

The history command creates a temporary local clone without hard links, checks out commit 2951ebecda47a47916ec9a06650a6ed9455b1752 in detached mode, calls the original restore utility, verifies the exact detached copy and runs the original freeze validator. It checks 401 V1 blobs, historical working bytes and eight guard dependencies. The [historical instructions](../Benchmark_V2/reproducibility/README.md) apply at that commit. Running the original utility at current HEAD will reject the new root README. Do not edit historical hashes to work around that check. Allow temporary storage for two trees and avoid shallow clones. On Windows shorten TEMP and the checkout path if the filesystem rejects long paths. A checksum failure warrants a new clean clone before any interpretation.

## Evidence boundary

The public paths support checking the released summaries and reading synchronized traces. The original run directories reference grant records, raw state transitions, account-specific material, locally installed libraries and historical HEAD checks. A fresh clone intentionally cannot recreate live settlement, sign off on unsealed prefixes, run the private event-chain rebuild or regenerate reports that consume that state. Do not run archived scripts to repair these missing inputs. The [dependency list](requirements.txt) also records versions for archival code and is not a requirement for reading the study.
