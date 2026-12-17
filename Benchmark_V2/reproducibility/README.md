# Reproduce the offline scientific checkpoint

Git stores normalized blobs for many historical files. The accepted Windows working tree used CRLF for 203 files whose blobs used LF. Six other historical files need LF even when Git would automatically write CRLF. The frozen guard checks require the recorded working bytes of eight dependencies. Changing one global Git setting cannot reproduce both groups reliably.

## From the repository root

Use Python 3.11 and the benchmark's existing offline dependencies. Start with a clean checkpoint checkout. In PowerShell run each command separately and stop on any nonzero exit.

```powershell
git status --short
Get-FileHash Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json -Algorithm SHA256
Get-FileHash Benchmark_V2/reproducibility/CHECKPOINT.sha256 -Algorithm SHA256
python -B Benchmark_V2/reproducibility/restore.py --verbose
python -B Benchmark_V2/reproducibility/restore.py --output ../Agent_Eval_verified
python -B ../Agent_Eval_verified/Benchmark_V2/reproducibility/restore.py --exact
python -B -O ../Agent_Eval_verified/Benchmark_V2/qa5b/resolution/freeze.py
git status --short
```

Compare the inventory digest to the value supplied with the checkpoint before executing code. CHECKPOINT.sha256 covers the new utility, regression script, both READMEs and all other V2 checkpoint files except the inventory itself. Paths are relative to the repository root. V1 is covered by the original manifests. The approved freeze SHA-256 is `18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b`. The existing freeze script has a publication mode if its manifest is absent. Run it only after the exact check succeeds with the approved manifest present.

The default check writes nothing. Success means all inputs match or can be reconstructed exactly. The verbose option lists differences. Use --exact to require zero reconstructions. When Git metadata is present the utility also compares all 401 HEAD blob IDs. In a detached tree it independently recomputes each canonical Git blob ID and SHA-256. Only CRLF to LF normalization and LF to CRLF expansion are considered. Both canonical and historical targets must match their pinned digests. V2 files always require exact bytes.

Only --output creates files. Choose a nonexistent sibling with an existing parent. The utility preflights all inputs and writes a detached copy using exclusive creation. It excludes .git and unrelated local files. Existing identical output is verified without rewriting it. A conflicting or partial destination fails closed. If interrupted, use a different new directory. Keep input and output stationary while running. Never merge the reconstructed tree back into the repository. No Git settings, index entries or source files are changed.

## Limits and regression check

Tested on Windows with Git LF and automatic CRLF exports. Native Linux and macOS execution remain unverified. Use a short path to avoid Windows path length limits. Use a trusted checkout on a regular filesystem without symlinks or junctions. File contents are verified, not permissions or timestamps. The inventory is specific to this checkpoint. Later versions need their own inventory.

Run `python -B Benchmark_V2/reproducibility/test_restore.py` in a Git checkout to exercise temporary reconstructions and negative controls. The test exports committed V1 blobs twice using command-local Git settings and overlays the exact proposed V2 files. It runs the original freeze verifier in the detached tree. The tests require temporary disk space and do not make network calls.
