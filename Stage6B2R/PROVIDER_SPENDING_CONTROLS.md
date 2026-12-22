# Verification key

The previously checked research key has a project-scale limit. It cannot isolate this tranche. No key was created, changed, revoked or disclosed. No current balance check was necessary because the offline admission prerequisites failed.

1. Select the intended workspace and visit [OpenRouter Keys](https://openrouter.ai/settings/keys).
2. Create a separate standard key named Agent Eval 6B2 verification. Set the one-time credit limit to $0.02, reset N/A and a short expiration. Include BYOK spending if applicable. If two cents is not accepted, stop without rounding up.
3. Use this key only for diagnostics. Keep the existing key and Stage6A/.env unchanged. Supply the temporary value through the private process environment OPENROUTER_API_KEY when a reviewed live adapter is ready. Do not paste it into chat, shell history, logs or a tracked file.
4. Before any grant verify the key limit, reset, usage, effective budget and available account credits. The lowest applicable headroom wins. Do not combine balances. The $0.02 comes from the existing project integration allocation.
5. After every attempt wait for billing agreement. Leave ambiguous charges outstanding. A separate key isolates attribution but still shares account credit. Settlement lag can allow overshoot even for sequential requests.

See [key configuration](https://learn.openrouter.ai/courses/first-request/create-an-api-key), [limit inspection](https://openrouter.ai/docs/api/reference/limits) and [observed overshoot](https://openrouter.ai/blog/tutorials/llm-cost-per-customer/).
