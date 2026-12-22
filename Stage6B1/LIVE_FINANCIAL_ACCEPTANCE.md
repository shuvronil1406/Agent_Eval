# Financial controls 6B.1.0

The single accepted project.sqlite is the only production path. Its resolved path hash is pinned to this installation. Other roots fail closed. No production database was opened for writing. A separate provider_grants table isolates live states from frozen simulation requests. The fixture subclass runs in temporary SQLite files. Trust the local executable and database integrity. This cannot prevent an administrator deleting files, changing source, or using the key outside the project.

BEGIN IMMEDIATE serializes the balance check and reservation. Every unresolved row blocks admission. A separately reviewed immutable approval must pin all fields and expire within the validity of pricing and balance evidence. The six headrooms in nano-USD are account, key, enforced budget, experiment, model and run. The rate vector is input, completion, additional cache read, cache write, extra reasoning surcharge and fixed fee. Unknown entries block. Input, output and surcharge ceilings must be verified before signing. Only one integration tranche is implemented. Total spendable project ceiling is $8 after protecting $1.41 and leaving $0.000937168 untouched. Integration remains $0.50, with the additional $0.020 global plan cap, four reservations including releases, and $0.005 per request.

SHA-256 binds the exact plan entry and canonical JSON payload. Only the token digest is stored. Consumption moves pending to uncertain before I/O. Expired or modified grants fail. Only unused pending grants can release. Reconcile consumed calls from verified billing evidence. Do not retry ambiguous attempts. Excess or identity discrepancies retain charges and block the project. No active approvals exist. No live POST bridge exists in this version. The read-only companion monitor prints provider, authorization, pending, uncertain, confirmed and released rows separately from simulations without modifying the original dashboard.

Run from repository root

    python -B Stage6A/validate.py
    python -B Stage6B1/test_authority.py
    python -B Stage6B1/monitor.py
    python -B Stage6B1/verify.py

The synthetic tests cover races, grant replay, changed bodies, routing, duplicate reservations, expiry, unknown rates, protected project capacity, aggregate limits, pending and excess charges, zero retries and restart reconciliation. The Stage 6A boundary tests cover redaction. No successful provider transaction is claimed.
