# Publication boundaries and provenance

The historical base is 2951ebecda47a47916ec9a06650a6ed9455b1752. The published handover adds research records through Qwen trial 1. Git history retains the exact original root README. Use the pinned checkout described in [reproduction](README.md) to run the original restoration mechanism.

## Integrity layers

- [Public byte inventory](inventory.json) lists SHA-256 values for research additions. It excludes itself and top-level narrative files subject to checkout line endings. Nested attributes keep published evidence byte-exact. The source manifests still refer to their original inputs, including withheld files. The public verifier checks the available subset and separately verifies original Qwen result hashes.
- [Exclusion register](exclusions.json) identifies withheld operational artifacts and their original digests. No source manifest was regenerated to hide exclusions. Missing files cannot be recovered from these hashes.
- Stage6B1/VERIFIED_MODEL_REGISTRY.json contained historical account fields. Its [public derivative](exports/VERIFIED_MODEL_REGISTRY.public.json) retains the model records, profiles and catalog timestamp and removes the top-level account object. The [discovery report derivative](exports/PROVIDER_DISCOVERY_REPORT.public.md) omits account and authenticated-read details. Originals remain local. Hashes for derivatives belong to the public inventory only.
- Original Qwen worker AUTH and embedded authorization manifests, queue state, temporary markers, private subprocess directories and the operational project ledger remain local. Planning documents, closed admission summaries, SHA references, error categories and user-supplied prompt archives are documentary only. The result RUN_MANIFEST under PrincipalResults is a closed receipt export, distinct from worker manifests.
- The six previously tracked SQLite files are historical scripted/index evidence. The later live project database mixes provider and private execution information and is excluded. Use published episode records, diagnostic summaries, settlements and reconciliations instead. This does not independently verify the provider bill.
- Original environment files, private keys, caches, copied packages, developer tooling, browser profiles, machine-specific artifacts, scratch runs, incomplete manuscript renders and the administrative publication prompt are outside the handover. The [empty template](../Stage6A/.env.example) illustrates configuration without granting access. Local dependency versions are recorded in [requirements.txt](requirements.txt). There is no LFS requirement.
- The independent [analysis snapshot](analysis-snapshot/README.md) is a pre-existing offline export. Official results remain under [PrincipalResults](../PrincipalResults/README.md). No additional episodes, model queries or manuscript generation were performed for this publication.

## Limits

Source archives and historical scripts may embed old paths and assumptions. Archived links are relative to their original execution contexts and some targets are private. Only the offline checks in this guide are supported from the public clone. Parameter and model checks are dated observations. No present-day provider availability or billing state is implied.
