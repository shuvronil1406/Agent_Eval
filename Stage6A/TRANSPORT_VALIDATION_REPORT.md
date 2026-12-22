# Stage 6A offline validation

Run from the exact historical checkout with the accepted Python and Chromium dependencies. No API key is needed.

```powershell
python -B Stage6A/validate.py
python -B Stage6A/test_offline.py
python -B Benchmark_V2/reproducibility/restore.py --exact
Push-Location Benchmark_V2
python -B -O qa5b/resolution/freeze.py
python -B audit_runs.py
Pop-Location
```

The first command checks the integration inventory and base diff, then runs all four checks. Only maintainers deliberately refreshing evidence should run `python -B Stage6A/validate.py --record`. It replaces the log, validation evidence and inventory. SHA-256 covers exact bytes. The inventory excludes itself.

All 25 offline tests passed. See tests.log for names and VALIDATION_EVIDENCE.json for check results. Test databases and recordings are temporary. The wire test mocks both connection and grant locally. The deployed grant predicate always rejects.

- Compared scripted and fixture-driven Chromium episodes for F1-2, E2-3 and E1-3 at every L0 through L4 level. All 15 pairs matched on outcome and projected event sequences including observations, actions, decisions, dispatch and progress. These checks sample the pipeline. They do not measure live model performance.
- Exercised malformed JSON, unsupported actions, interrupted episodes, streaming, private observation rejection, identity mismatch, credential echo, routing and parameter rejection, absent usage and optional counts, authentication, credit, timeout, duplicate IDs, bounded retry, concurrent admission, exhaustion, unknown pricing, pending and excess charges.
- Chromium loaded all 72 task options, ran a fixture, checked repeat intervention, replayed usage and checked observer filtering. Sentinel tests inspected event and stored recording data. Live control timing, provider billing, real reasoning behavior and cancellation remain unverified.
- Historical verifier confirmed 401 canonical and exact inputs, eight guard dependencies and no required restoration. Freeze verifier confirmed 25 direct artifacts. Archive audit reconciled 360 full and 60 demo episodes plus the later custom simulation.

The initial inventory attempt preceded documentation completion. Its test phases passed and the missing-file error prevented a partial inventory. Regenerate only with all listed files present.
