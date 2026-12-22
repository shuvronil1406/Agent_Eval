# Stage 7A | conditional go for first matched unit only

Planning complete, spending $0.00. 240 conditional rows, zero eligible for launch. Recommendation M4/M5 pending the reviewed pilot grant policy, tested pilot integration, fresh price and credential checks and separate approval. No live probe. Gemma proposal is optional and separate. No enrollment into Stage 7B.

From the repository root, verify the sealed offline artifacts with the existing Python and Playwright Chromium environment

    python -B Stage7A/verify.py

For reproduction in a working copy use the following in Stage7A. The scheduler only produces metadata. No episode is invoked.

    python -B baseline.py
    python -B history.py
    python -B plan.py
    python -B report.py
    python -B verify.py

refresh.py is optional public network access and writes a separate review snapshot when a sealed snapshot exists. No key is needed. The earlier manifest and freeze verifiers were inspected for writes. Only existing-target verification branches and hash-only checks ran, with mutation-capable QA log drivers and regeneration paths excluded. No credentials copied. V1 hashes, archive inventory, all transitive stage file lists, metric definitions and protocol bindings are checked against the pinned chain. Inherited tests are identified separately. The planning dashboard has filters and draft details only. Full CSV and JSON evidence accompanies it.
