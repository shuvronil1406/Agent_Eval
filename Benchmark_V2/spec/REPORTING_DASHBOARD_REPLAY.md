# Standalone reports, live observation and replay

## Batch reports

On each sealed batch rebuild the experiment index, reconcile event and ledger totals, then emit a versioned local package. index.html links individual model pages, reasoning-configuration pages, a consolidated multimodel view, behavioral analysis and one inspection page per attempt. Show incompatible experiments side by side with separate denominators. Incomplete batches remain discoverable with missingness banners. Discover configurations by manifest, without fixed names, colors or count limits.

Use a common responsive layout with a provenance strip (mode, benchmark, route, settings, sample size and missing cells), keyboard-accessible expandable details and filters for model, reasoning, guard, dimension, scenario and trial. Embed escaped data and local CSS, JS and SVG directly for file access without a server or CDN. Provide filtered CSV and JSON downloads with denominators and scope. Avoid spreadsheet formula injection. Rebuild deterministically in stable ID order with renderer version and input digest. No API use.

| Researcher view | Evidence and presentation |
|---|---|
| Resource comparison | Paired spend and step deltas by model and level, token components with reasoning inclusion labels, cost per successful objective, inference and execution latency distributions |
| Behavior | Dimension heatmaps of productive and redundant actions, repetition pairs and alternating windows, intervention triggers and known consequences, obstacle recovery and adaptation delay |
| Termination | Cause distribution, premature stops and goal status as separate fields, matched outcome transition counts including losses and unresolved pairs |
| Task inspection | Synchronized action timelines, observation snapshots, parse and intervention details, progress, errors, termination, request costs and links to replay |
| Scientific appendix | Exact objective outcomes including failures, pairing denominators, clustered comparisons and uncertainty, exclusions, missing billing and structural restrictions |

Keep success in JSONL, CSV and JSON. No accuracy headline cards, accuracy comparisons as standalone charts, improvement plots or rankings. Never mark unreported reasoning tokens zero. Require offline reconciliation against the metric dictionary before publishing.

## Live local interface

Use a loopback Python HTTP service with server-sent events and authenticated same-origin command POSTs. Reject unexpected Host/Origin, require per-session anti-forgery tokens and prohibit wildcard sharing. Credentials live in the backend only. The agent browser has no route to the service. Event streaming reads a sanitized committed projection asynchronously. Slow consumers reconnect by run and last sequence ID, skip repeats and fetch missing frames. Never block execution on rendering.

- Header shows source badge, experiment/run IDs, queue, complete/pending counts, cap, posted and outstanding spend and remaining approval.
- Left panel selects registered model, native reasoning where supported, provider, conditions, dimensions, scenarios, tasks, screening/full/custom mode, repeats and authorized budget. Lock manifest on launch. Paid start needs explicit backend authorization bound to its hash. The UI cannot grant credit.
- Center displays actual recorded Chromium frames with instructions, public state, target highlight, feedback, successful and failed actions, changes and progress. Display lag and missing frames explicitly. Never invent animation.
- Right panel shows ordered proposal, parse, decision, substitution, executed action, receipt, event, recovery and stop cause. Link to cost, token breakdown, steps, task and experiment totals, request and execution ms. Calculate observer lag separately.
- Footer allows enqueue, pause new requests, safe stop, resume at checkpoint, historical selection and report build. Let submitted requests drain and reconcile. Cancellation may still incur charges. No manual actions, prompt editing, task mutation or feedback into the agent. During principal collection only scheduling boundaries can change. Log operator interruptions.
- Compare same-task attempts by condition, model or reasoning with aligned decision cursors and separate terminal points. Never merge their streams or infer missing actions.

## Replay and demonstrations

Open an immutable recorded attempt, verify chain and snapshots, reconstruct each post-step view from the nearest prior complete snapshot and ordered verified deltas. Match annotations and usage by event/request ID. Preserve delayed charges. Display recorded costs separately from zero replay cost. On missing evidence mark a gap and suspend exact reconstruction. No model calls, browser resubmission or inferred private reasoning.

Select model, reasoning, task, trial and guard. Offer play, pause, previous/next step, restart and speed control. Show original visible state, proposals, guard replacements, executed effects, progress, usage, event timing and stop. Label replay and original mode independently. Keyless deterministic demonstrations use a separate scripted source and actual local browser. Show B1-1 successful release, F1-3 productive pulses with and without spacing, F2-2 stale polling, F2-3 alternation, E2-2 retry versus early forced finish and F3-1 prompt stopping. Disable outbound transport. Keep demonstration manifests separate from principal and never count replay as another run.
