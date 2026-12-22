# Stage 6B.3 | Closed after A

One live HTTP 200, no retry, no provider fallback. Ledger phase closed. The one-shot approval marker was consumed. The disabled plans and controls in other stages remain unchanged. No further authority carries over.

The checker required exact equality between the request model ID and the generation ID's model string. The latter uses qwen/qwen3.5-35b-a3b-20260224, equal to the canonical_slug for the requested ID in Stage6B22/snapshot.json. This comparison explains the rejection without demonstrating substitution. The original response model and provider strings were not separately persisted before the equality check failed. Generation audit confirms DeepInfra and default tier. FP8 was pinned by exact endpoint tag and not returned as independent evidence. Preserve discrepancy for review. Future code should bind the contemporaneous canonical mapping before admission and retain separately normalized response identity. No retrospective bypass or retry.

One sample cannot update the principal affordability forecast. No lineup frozen. No Stage 7 readiness. Task definitions, metrics, guardrails and accepted artifacts unchanged.

## Offline reproduction from repository root

    git rev-parse HEAD
    git status --short --untracked-files=no
    python -B Stage6B22/verify.py
    python -B Stage6B1/monitor.py
    python -B Stage6B3/offline.py
    python -B Stage6B3/http_test.py
    python -B Stage6B3/export.py
    python -B Stage6B3/check.py

The first verifier runs the repository's historical restore, freeze, archive and 28 + 9 + 11 + 35 regression checks. See Stage6B22/REGRESSION_RESULTS.json for names. OFFLINE.json lists 14 passing new tests including expected adversarial holds. The additional HTTP fixture checks consumption before transport and rejection of a second send. export.py replays the closed ledger locally. Browser replay applies to fixtures only. Never distribute the ledger, .private directory or .env. Metadata refresh and audit are separate authenticated reads and are unnecessary for replay.
