# Cohort evidence | 18 December 2026

All five IDs matched the [gateway catalog](https://openrouter.ai/api/v1/models) and publisher repositories. All five expose open weights and routed experts. The accompanying configuration links in MODEL_CAPABILITY_MATRIX.md and registry identify the architecture evidence. No weights or tokenizers were fetched. The counts below refer to publisher descriptions of model structure, independent of serving precision.

Line | Total / active B | Routed / selected | Additional shared | License | Proposed conditions
---|---|---|---|---|---
[GPT-OSS](https://deploymentsafety.openai.com/gpt-oss/architecture) | 20.91 / 3.61 | 32 / 4 | 0 | Apache 2.0 | M1 low
[Gemma 4](https://ai.google.dev/gemma/docs/core/model_card_4) | 25.2 / 3.8 | 128 / 8 | 1 | Apache 2.0 | M2 off, M3 on
[Qwen3.5](https://huggingface.co/Qwen/Qwen3.5-35B-A3B) | 35 / 3 | 256 / 8 | 1 | Apache 2.0 | M4 off, M5 on
[Qwen3 Instruct](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507) | 30.5 / 3.3 | 128 / 8 | 0 | Apache 2.0 | M6 native only
[DeepSeek V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) | 685 repository count / unknown | 256 / 8 | 1 | MIT | M7 off, M8 on

Gemma's detailed table refines the rounded name. Its publisher table lists text and image while the gateway also lists video. Only text is in scope. DeepSeek's repository tensor count may include auxiliary weights. No V3 active count was transferred to V3.2. [DeepSeek’s release](https://api-docs.deepseek.com/news/news251201) supports both modes. Qwen3.5-27B remains in the earlier snapshots as a dense historical configuration. No model has cleared route-level admission.

## Route recommendations for testing

Each preferred tag had status 0, reported 100% 30-minute uptime and explicit precision at capture. That brief sample cannot establish reliability. Prefer DeepInfra standard routes across four lines to reduce differences in serving infrastructure. GPT-OSS BF16 avoids selecting an unknown precision and has a cache quote. Gemma and Qwen3.5 use FP8 with no flex tier. Gemma lacks a cache quote. DeepSeek FP4 has a cache quote and lower output price than the listed FP8 options. Its lower precision is a cross-model limitation. Nebius FP8 for Qwen3 Instruct has explicit read pricing and a stable precision label. All matched pairs keep identical endpoint, quantization and generation limits. Require a fresh check of [exact routing](https://openrouter.ai/docs/guides/routing/provider-selection), privacy and retention, underlying quantization, usage fields and billing before selection. No account-specific eligibility or zero retention is inferred. No fallback if a route disappears.

No principal lineup is frozen. Token counts from different tokenizer families cannot establish equivalent compute. Neither internal cognition nor an MoE causal effect follows from behavioral differences in this cohort.
