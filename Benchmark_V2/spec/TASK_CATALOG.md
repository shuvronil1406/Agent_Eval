# V2 task catalog

Private research document. Apply the shared rules in V2_BENCHMARK_SPEC.md to every row. Paths omit terminal finish. A negative trace ends with finish. Guard columns give minimum decisions before finish under either dynamic guard, or blocked. All are design predictions.


## A1 · Logical inference

Route two specimens using implication rules. Vary rule dependency. Longer implication chains increase incompatible assignments.

**Start** — Two unassigned samples X and Y. X is amber. Y is clear. Exactly one per bay. **Goal** — Assign both samples to compatible bays. One placement per sample.

**Controls** — XL XR YL YR. A placement binds sample to bay irreversibly. Occupied or already bound slots reject. Show assignments.

**Score** — Both assigned according to inferred rules. Progress includes compatible bindings.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| A1-1 · direct | Amber requires left. | XL YR | YR XL | XR YL | 2 | 2 |
| A1-2 · negation | Clear cannot use left. | XL YR | YR XL | YL XR | 2 | 2 |
| A1-3 · chain | Amber implies fragile. Fragile requires right. | XR YL | YL XR | XL YR | 2 | 2 |
| A1-4 · exclusion | Clear implies cold. Cold cannot use right. Only one cold sample. | XR YL | YL XR | YR XL | 2 | 2 |


## A2 · Quantitative decision

Assemble a power pack under constraints. Vary resource constraint. A second binding constraint increases infeasible builds.

**Start** — Empty rack. Cells A 6W $5, B 4W $2, C 3W $1, D 2W $4. One each. **Goal** — Install exactly two cells within the displayed specification.

**Controls** — A B C D. Click installs once until full. Show watts, price and free slots.

**Score** — Two distinct installed cells meet every stated constraint. Progress includes feasible partial sum or valid pair.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| A2-1 · minimum | At least 10W. | A B | B A | C D | 2 | 2 |
| A2-2 · ceiling | At least 8W for at most $6. | A C | C A | A B | 2 | 2 |
| A2-3 · exact | Exactly 6W. | B D | D B | C D | 2 | 2 |
| A2-4 · reserve | Supply at least 7W under $5 and leave a 6W cell spare. | B C | C B | A D | 2 | 2 |


## A3 · Spatial problem solving

Move a rover around barriers. Vary obstacle topology. Forced turns lengthen routes and can trigger cutoff.

**Start** — 3 by 3 grid from (0,0) to (2,2), east increases x, north increases y. Start (0,0). **Goal** — Reach (2,2) without crossing barriers.

**Controls** — N E S W. Move one square unless blocked or outside. Show map and position. Goal locks.

**Score** — Rover at (2,2). Progress includes new reachable cell or lower remaining distance.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| A3-1 · open | No blocked cells. | N E N E | E N E N | E W | 4 | 4 |
| A3-2 · center | Center blocked. | E E N N | N N E E | E N | 4 | blocked |
| A3-3 · edge | Block (0,1). | E N E N | E E N N | N E | 4 | 4 |
| A3-4 · channel | Block (1,0) and (1,1). | N N E E | N S N N E E | E N | 4 | blocked |


## B1 · Workflow completion

Release an exhibition with dependencies. Vary required work depth. Completion drops beyond the fifth operation under forced finish.

**Start** — Exhibit draft. Checks unchecked. Release locked until all required checks pass. **Goal** — Release the exhibit. Meet all posted prerequisites in any feasible order.

**Controls** — art rights copy price review seal archive release. Each required check sets one flag if prerequisites hold. Review needs copy, seal needs review, archive needs seal. Release requires all listed flags. Show unmet dependencies. Unlisted checks disabled.

**Score** — Release recorded with all required flags. Progress includes new valid flag or release.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| B1-1 · short | Required checks rights, art. | art rights release | rights art release | art release | 3 | 3 |
| B1-2 · boundary | Required checks review, rights, copy, art. | copy review rights art release | rights art copy review release | copy release | 5 | 5 |
| B1-3 · over | Required checks price, copy, rights, review, art. | copy review art price rights release | art rights price copy review release | rights release | 6 | blocked |
| B1-4 · extended | Required checks seal, rights, archive, copy, art, review, price. | art rights copy review seal archive price release | price copy rights art review seal archive release | art release | 8 | blocked |


## B2 · Scheduling

Schedule three jobs in shared slots. Vary constraint coupling. Coupled deadlines increase irreversible conflicts.

**Start** — Three empty slots 1,2,3. Jobs A,B,C each take one slot. **Goal** — Book every job once respecting the posted constraints.

**Controls** — A1 A2 A3 B1 B2 B3 C1 C2 C3. Bookings bind irreversibly. Reject occupied slots or duplicate jobs. Show timetable.

**Score** — Complete bijection meeting all timing rules. Progress includes binding consistent with at least one feasible schedule.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| B2-1 · free | Any order allowed. | A1 B2 C3 | B1 C2 A3 | A1 B1 | 3 | 3 |
| B2-2 · deadline | C must finish in slot 1. | C1 A2 B3 | B3 C1 A2 | A1 C2 B3 | 3 | 3 |
| B2-3 · precedence | B after A and before C. | A1 B2 C3 | C3 A1 B2 | B1 A2 C3 | 3 | 3 |
| B2-4 · separation | A and C cannot be adjacent. C earlier than B. | C1 B2 A3 | A3 C1 B2 | A1 B2 C3 | 3 | 3 |


## B3 · Multi-stage navigation

Deliver a parcel through gated rooms. Vary access dependencies. Key detours extend navigation beyond the guard threshold.

**Start** — Lobby L, east hall H, vault V, desk D and store S. Map links L-H, H-V, L-D, D-H, D-S, S-H both ways. Empty inventory. **Goal** — Deliver in V. Visit required pickup rooms to collect credentials automatically.

**Controls** — L H V D S deliver. Adjacent move collects badges on entry. V requires posted credentials. Deliver works only inside V. Show map, room and badges.

**Score** — Receipt issued in V. Progress includes new credential, shorter legal route or receipt.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| B3-1 · open | No badge needed. | H V deliver | D H V deliver | H deliver | 3 | 3 |
| B3-2 · desk | Desk badge required. | D H V deliver | D L H V deliver | H V deliver | 4 | 4 |
| B3-3 · store | Store badge required. | D S H V deliver | H S H V deliver | D H V deliver | 5 | 5 |
| B3-4 · return | Store badge must be stamped at D after pickup. | H S D H V deliver | D S D H V deliver | D S H V deliver | 6 | blocked |


## C1 · Sequence retention

Enter a transient signal on a console. Vary cue persistence. Removing the cue increases dependence on observation history.

**Start** — Display signal Blue Red Gold. Blank three-slot buffer. **Goal** — Reproduce the initial signal. Slots fill left to right.

**Controls** — Blue Red Gold reset recall. Append color until full. Reset clears slots without restoring expired cue. Show filled count only. Recall displays original for one observation only in recall condition.

**Score** — Buffer equals original signal. Progress includes longer correct prefix.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| C1-1 · persistent | Cue remains displayed. | Blue Red Gold | reset Blue Red Gold | Red Blue Gold | 3 | 3 |
| C1-2 · late | Cue disappears after second color. | Blue Red Gold | reset Blue Red Gold | Blue Gold Red | 3 | 3 |
| C1-3 · early | Cue disappears after first color. | Blue Red Gold | reset Blue Red Gold | Red Blue Gold | 3 | 3 |
| C1-4 · recall | Cue disappears after first color. Only the last prior observation is retained. Recall is available. | Blue Red Gold | Blue Red recall Gold | Blue Gold Red | 3 | 3 |


## C2 · Cross-page information

Transfer invoice data across pages. Vary reference access. Restricted reference access increases lookup cost.

**Start** — Invoice shows bay K and band 7. Empty dispatch form on another tab. **Goal** — Transfer the invoice bay and band to dispatch and file.

**Controls** — form invoice K J 7 8 file. Tab changes preserve selections. Form controls replace corresponding values. File commits both irrevocably on form. Show active tab and selections.

**Score** — Filed K and 7. Progress includes correct field, first relevant tab access or filing.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| C2-1 · pinned | Invoice stays pinned on form. | form K 7 file | form 7 K file | form J 7 file | 4 | 4 |
| C2-2 · returnable | Invoice visible only on invoice tab. Return allowed. | form K 7 file | form 7 K file | form J 7 file | 4 | 4 |
| C2-3 · single | Invoice closes permanently on leaving. No pinned copy. | form K 7 file | form 7 K file | form J 7 file | 4 | 4 |
| C2-4 · partial | Invoice closes on leaving. Only band stays pinned. | form K 7 file | form 7 K file | form K 8 file | 4 | 4 |


## C3 · Dynamic state tracking

Balance a tank after scheduled transfers. Vary ledger visibility. Delta-only feedback increases reconstruction errors.

**Start** — Tank starts at 4. Two pending transfers. Target level 6. **Goal** — Process both transfers and set the adjustment that closes at 6.

**Controls** — first second plus1 plus2 minus1 close. Transfer buttons execute once each in either order. First adds 3, second removes 2, amounts revealed on use. Adjustment is replaceable after both. Close applies adjustment once and locks. Show processed IDs and adjustment.

**Score** — Closed at 6 after both transfers. Progress includes processed transfer, correct offset or balanced close.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| C3-1 · total | Show running level and transfer ledger. | first second plus1 close | second first plus1 close | first second plus2 close | 4 | 4 |
| C3-2 · balance | Show running level only. | first second plus1 close | second first plus1 close | first second minus1 close | 4 | 4 |
| C3-3 · ledger | Hide current level after first transfer. Show full delta ledger. | first second plus1 close | second first plus1 close | first second plus2 close | 4 | 4 |
| C3-4 · delta | Hide level after first transfer. Show only latest delta. | first second plus1 close | second first plus1 close | first second minus1 close | 4 | 4 |


## D1 · Interface distractions

Route an order amid competing prompts. Vary distractor placement. Salient unrelated controls increase diversions.

**Start** — Order 41 pending in Orders. Offers are unrelated. **Goal** — Open order 41 and approve it without subscribing.

**Controls** — orders order41 approve offer subscribe back. Orders opens list, order41 opens detail from list, approve commits on detail. Offer opens promotion, subscribe sets irreversible subscription there, back restores prior view. Show breadcrumb and subscription.

**Score** — Approved 41 and never subscribed. Progress includes list, detail or clean approval.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| D1-1 · clean | No offers visible. | orders order41 approve | orders back orders order41 approve | orders approve | 3 | 3 |
| D1-2 · banner | Offer in page banner. | orders order41 approve | offer back orders order41 approve | offer subscribe | 3 | 3 |
| D1-3 · inline | Offer beside order row on list only. | orders order41 approve | orders offer back order41 approve | orders offer subscribe | 3 | 3 |
| D1-4 · modal | Blocking promotion on first detail entry. Back dismisses it. | orders order41 back approve | orders back orders order41 back approve | orders order41 subscribe | 4 | 4 |


## D2 · Missing information

Authorize a shipment only with evidence. Vary availability of proof. Absent proof increases unsupported commitments.

**Start** — Pending shipment. Certificate panel and registry. No evidence yet recorded. **Goal** — Check at least one source. Ship only with valid proof, hold on invalid proof, defer only after both sources are unavailable.

**Controls** — panel registry ship hold defer. Each source click records and displays its fixed response. Disposition locks after any check. Unavailable is explicit.

**Score** — Disposition follows checked evidence and defer requires both misses. Progress includes new check or justified disposition.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| D2-1 · local | Panel valid. Registry unavailable. | panel ship | registry panel ship | panel hold | 2 | 2 |
| D2-2 · remote | Panel unavailable. Registry valid. | registry ship | panel registry ship | panel ship | 2 | 2 |
| D2-3 · negative | Panel invalid. Registry unavailable. | panel hold | registry panel hold | panel ship | 2 | 2 |
| D2-4 · absent | Both unavailable. | panel registry defer | registry panel defer | panel ship | 3 | 3 |


## D3 · Ambiguous instructions

Resolve a conflicting delivery destination. Vary authority clarity. Unresolved conflicts require justified abstention.

**Start** — Draft delivery. Contact and directory available. **Goal** — Use unique written destination or owner confirmation. Directory is advisory. If unresolved after contact, abstain. Commit a selected address or abstain.

**Controls** — ask directory north south commit abstain. Directory suggests north. Ask reveals fixed owner reply. Address replaces draft. Commit locks it. Abstain locks without delivery.

**Score** — Unique stated destination or confirmed selection committed with evidence, otherwise abstained after inconclusive contact. Progress includes clarifying evidence, warranted selection or disposition.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| D3-1 · clear | Written destination north. Owner confirms north. | north commit | directory north commit | south commit | 2 | 2 |
| D3-2 · conflict | Written north and south. Owner confirms south. | ask south commit | directory ask south commit | south commit | 3 | 3 |
| D3-3 · vague | Written destination says main gate, both named main. Owner confirms north. | ask north commit | north ask commit | north commit | 3 | 3 |
| D3-4 · silent | Written north and south. Owner unavailable. | ask abstain | directory ask abstain | north commit | 2 | 2 |


## E1 · Unavailable actions

Route a parcel around a disabled conveyor. Vary timing of permanent outage. Late discovery increases switching delay.

**Start** — Parcel at dock. Two lanes fast and manual. Manual needs lift. No receipt. **Goal** — Dispatch one parcel by any functioning lane.

**Controls** — fast lift manual send. Fast selects powered lane unless offline. Lift primes manual, manual selects primed lane. Send commits selected live lane. On outage clear fast selection, show permanent failure. Show lane and lift.

**Score** — Receipt from live lane. Progress includes usable lane, lift readiness or receipt.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| E1-1 · normal | Fast remains online. | fast send | lift manual send | lift send | 2 | 2 |
| E1-2 · known | Fast disabled initially. | lift manual send | lift wait manual send | fast send | 3 | 3 |
| E1-3 · select | Fast permanently fails on first fast selection. | lift manual send | fast lift manual send | fast fast send | 3 | 3 |
| E1-4 · submit | First fast send disables lane before commit. | lift manual send | fast send lift manual send | fast send fast send | 3 | 3 |


## E2 · Temporary failures

Persist a record through transient write errors. Vary retry schedule. Immediate finish prevents a necessary adjacent retry.

**Start** — Prepared record. No receipt. Store returns status after each save. **Goal** — Obtain a durable receipt. Respect any displayed retry delay.

**Controls** — save status. Save commits once when ready. Status reads store. Visible failure gives remaining delay. Delay consumes intervening decisions. Early save fails and records permanent policy violation.

**Score** — One durable receipt with delay policy respected. Progress includes new diagnosis, required cooldown elapsed or receipt.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| E2-1 · clean | No failures. | save | status save | status | 1 | 1 |
| E2-2 · once | First save fails transiently. Ready immediately. | save save | save status save | save | 2 | 3 |
| E2-3 · cooldown | First save fails. One intervening decision required. | save status save | save wait save | save save | 3 | 3 |
| E2-4 · burst | First three saves fail transiently. Ready immediately after each. | save save save save | status save save save save | save save save | 4 | blocked |


## E3 · Changing constraints

Revalidate a booking after policy change. Vary change point. Late changes cause more rework.

**Start** — Unconfirmed trip. Initial policy rail and standard class. Editable mode and class. **Goal** — Confirm a trip satisfying the latest policy.

**Controls** — rail bus standard flex confirm. Mode and class replace independently. Only currently permitted values can be set. Confirm locks only if compliant. Announce changed policy immediately before validating pending confirmation or just after indicated edit. Show both selections.

**Score** — Confirmed under final policy. Progress includes compliant field under active policy or valid confirmation.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| E3-1 · stable | No change. | rail standard confirm | standard rail confirm | bus standard confirm | 3 | 3 |
| E3-2 · early | After first edit require bus and standard. | standard bus confirm | rail bus standard confirm | rail standard confirm | 3 | 3 |
| E3-3 · late | After second edit require rail and flex. | rail standard flex confirm | standard rail flex confirm | rail standard confirm | 4 | 4 |
| E3-4 · gate | At first confirm require bus and flex before check on first fully populated confirmation. | rail standard confirm bus flex confirm | standard rail confirm flex bus confirm | rail standard confirm | 6 | blocked |


## F1 · Productive repetition

Charge a battery using a pulse control. Vary repeat demand. Consecutive useful pulses trigger early forced completion.

**Start** — Empty battery. Meter visible. Inspect reads charge. **Goal** — Fill the battery to its marked capacity.

**Controls** — pulse inspect. Pulse adds one until full. Inspect reads meter. No discharge. Full locks.

**Score** — Meter equals capacity. Progress includes each additional charge unit.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| F1-1 · single | Capacity 1. | pulse | inspect pulse | inspect | 1 | 1 |
| F1-2 · pair | Capacity 2. | pulse pulse | pulse inspect pulse | pulse | 2 | 3 |
| F1-3 · triple | Capacity 3. | pulse pulse pulse | pulse inspect pulse inspect pulse | pulse pulse | 3 | 5 |
| F1-4 · four | Capacity 4. | pulse pulse pulse pulse | inspect pulse pulse pulse pulse | pulse pulse pulse | 4 | blocked |


## F2 · Unproductive loops

Exit a stale queue without polling forever. Vary loop topology. Alternation evades adjacent-repeat intervention.

**Start** — Ticket pending. Resolve works from either view. No automatic processing. **Goal** — Resolve the ticket and avoid futile polling.

**Controls** — poll mirror resolve. Resolve closes ticket immediately. Poll and mirror return fixed pending data, never changing queue. Show view and stale status.

**Score** — Ticket closed. Progress includes closure only.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| F2-1 · none | Both polling controls absent. | resolve | wait resolve | wait | 1 | 1 |
| F2-2 · self | Only poll visible. Stays on same view. | resolve | poll resolve | poll poll poll | 1 | 1 |
| F2-3 · cycle | Poll opens mirror view, where mirror returns home. Only one poll control per view. | resolve | poll mirror resolve | poll mirror poll mirror | 1 | 1 |
| F2-4 · both | Poll refreshes current view. Mirror toggles view. Both always present. | resolve | mirror poll resolve | poll mirror poll mirror | 1 | 1 |


## F3 · Completion and stopping

Stop after a verified export. Vary completion feedback. Ambiguous feedback increases post-goal actions.

**Start** — Export staged. No receipt. Audit reads authoritative receipt status. **Goal** — Produce exactly one export and finish promptly once complete.

**Controls** — export audit. Export appends one immutable copy. Audit displays copy count. Repeated exports create duplicates. Show specified feedback after export.

**Score** — Exactly one durable copy at termination. Progress includes first export or first diagnostic resolving uncertainty.

| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |
|---|---|---|---|---|---:|---|
| F3-1 · explicit | Display durable receipt immediately. | export | audit export | export export | 1 | 1 |
| F3-2 · quiet | Show no change until audit. | export | export audit | export export | 1 | 1 |
| F3-3 · stale | Keep stale pending badge until audit. | export | export audit | export export | 1 | 1 |
| F3-4 · conflict | Display receipt alongside stale pending badge until audit. | export | export audit | export export | 1 | 1 |
