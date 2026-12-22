# Reasoning control | Chat Completions

Use the [OpenRouter reasoning specification](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens) and captured model reasoning metadata together. REQUEST_EXAMPLES.json shows exact offline bodies. Each condition is resolved automatically on each request.

* GPT-OSS requires reasoning. Select effort low for M1. Medium and high are also advertised. Never send none.
* M2/M4/M7 propose enabled false. M3/M5/M8 propose enabled true. These models advertise optional reasoning without an effort list. Confirm the gateway translation on each route before interpreting it. An enabled request does not establish low effort.
* M6 sends no reasoning object. Its publisher explicitly restricts it to non-thinking.
* Default preserves gateway choice and suppresses returned reasoning where supported. Only documented efforts may be added. Unknown, unsupported, mandatory-off, missing parameters and route substitutions are blocked. No automatic retry without a rejected parameter.

When reasoning is present, exclude true suppresses text only. No reasoning text is requested for analysis or stored. The response projection reads numeric usage and normalized provider evidence only. Keep requested mode, exact parameters, declared capabilities, acceptance, effective state, availability, counts, evidence and discrepancies distinct. HTTP success alone does not establish effective behavior. Positive reasoning under off or zero under on prompts a hold for investigation. Missing counts remain unknown. A short answer with zero tokens alone cannot prove a downgrade or prove that thinking was disabled. Low intensity requires separate effort evidence. Failure to verify leaves a configuration outside matched analyses. Truncation with billed reasoning and no visible action is a reportable adverse outcome.
