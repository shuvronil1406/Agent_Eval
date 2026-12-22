# Offline integration 6A.1.0

This sibling layer binds to the frozen benchmark through imports. It leaves task files, splits, initialization, interpretation, guardrails and scoring untouched. The integration registry adds hashed profiles indexed by configuration ID. Requested values and verified values are separate. Null means unknown or no requested override. Discovery candidates cannot dispatch. Simulation derives a separately hashed fixture route and synthetic price schedule.

## Wire contract

Use [Chat Completions](https://openrouter.ai/docs/api/api-reference/chat/send-chat-completion-request) over fixed-origin TLS with Bearer authentication, two messages, temperature, top_p and max_completion_tokens. Use [provider selection](https://openrouter.ai/docs/guides/routing/provider-selection) with one allowed and ordered route, required parameters and fallbacks disabled. Require returned model and provider identity. Explicit [reasoning effort](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens) is never silently removed. Excluding reasoning text does not disable reasoning. Do not store private reasoning.

Handle [HTTP and embedded errors](https://openrouter.ai/docs/api/reference/errors-and-debugging), bounded response sizes and [streaming](https://openrouter.ai/docs/api/reference/streaming) deltas. Closing a connection is best effort and cannot establish zero billing. Timeout is a socket timeout. No automatic provider substitution. See LIVE_FINANCIAL_ENFORCEMENT.md for the live lock.

Record local request and parent IDs, generation ID, latency, finish state, token counts, optional reasoning and cache details and decimal cost. Preserve missing values. Native denotes response fields, with simulated=true on fixtures. Estimates are separate. Check [account limits](https://openrouter.ai/docs/api/reference/limits) and reconcile generation charges separately before accepting live measurements.

## Episode and observer

pipeline.py binds the original episode function to a private copy of its globals with a provider port and recording stream. This depends on the exact runner interface. Revalidate on any version change. Only the public observation and public history enter the prompt. The visible assistant text goes unchanged to the existing parser. Keep decisions, substitution, dispatch, feedback, objective progress and terminal outcomes in the original event model. A transport failure interrupts the attempt. No evaluator data enters the prompt.

Run `python -B Stage6A/console.py serve` from the repository root and open http://127.0.0.1:8766 locally. Choose a profile with its associated reasoning setting and fixture route, task and level. The fixed diagnostic tape is independent of task goals. Pause acts between decisions. Resuming an interrupted recording creates a linked new attempt from reset. Inspect JSON and CSV, including negative outcomes. The original scripted interface remains at /scripted. Live dispatch is unavailable. Keep the loopback service private.
