# Financial safety · passed for local simulation

[Optimized suite](final_ops.log) and [cases](operations.py) exercise integer nano-USD reservations, independent SQLite connections and process death. No live transport, key, live approval or paid request. Actual spend $0.00.

Project $9.410937168. Integration $0.50, pilot $1.00, principal $5.00 and repeats $1.50 sum to $8.00. Reserve $1.41 and unallocated $0.000937168 are protected. The project file is anchored independently of experiment folder. Tests inject an isolated temporary file. The 2.1.0 simulated ledger stays historical and separate. No simulation is evidence of credit.

* Tested exact limits and one nano-dollar over at request, run, model, experiment, stage, project and protected-balance boundaries. Four workers across 20 experiments obtained exactly five $0.10 reservations in a $0.50 stage. Two alternative directories shared one exposure of $0.000002. Each interruption retained its charge.
* Unknown rates and missing prices block reservations. A duplicate request is rejected. Unknown settlement blocked new reservations across restart. Repeated identical settlement is idempotent. Conflicting amounts fail. Optional retry requires a posted failed parent in the same experiment, model and run, and a unique retry link. The runner defaults to no retries.
* A failed $0.15 charge against $0.20 released $0.05. A linked $0.11 retry against $0.10 produced $0.01 excess and blocked the ledger. Both excluded charges remained in the $0.26 total. Failed, retried and interrupted categories overlap and are never added twice.
* [Browser fixture](final_ui.log) reconciled $0.000053 simulated, including $0.000052 comparable and $0.000001 interrupted. Abrupt death retained $0.000001 pending. After simulated settlement it remained excluded. An unindexed attempt prevented silent resubmission.

Local transactions assume trusted code, one intact project ledger and reliable local locking. These tests cannot guarantee a remote provider's pricing, token bounds, effective routing, billing finality, timeout behavior, other account users or balance drift. No remote idempotency guarantee. Approval expiry, account and key reconciliation and native metering belong to the live integration gate.
