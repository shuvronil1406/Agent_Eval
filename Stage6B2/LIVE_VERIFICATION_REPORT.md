# 6B.2.0 preflight blocked

The approved base commit and all three manifests matched. The historical, freeze, archive and integration checks passed, including 28 integration and nine financial tests. Production ledger uninitialized. One public endpoint metadata GET. No inference, grants, balance changes initiated or private account data collected. No live bridge installation after the mandatory financial gate failed.

The [route contract](https://openrouter.ai/docs/guides/routing/provider-selection) and [endpoint listing](https://openrouter.ai/docs/api/api-reference/endpoints/list-all-endpoints-for-a-model) support chutes/fp8. The snapshot gives no separate prompt maximum. I could not verify upstream template overhead or a preflight bound for the fixed messages. The [price filter](https://openrouter.ai/blog/tutorials/how-to-get-the-lowest-cost-llm-inference-on-openrouter/) limits unit rates. It cannot establish a total token bound.

At 180 nano-USD per input token and 1500 per completion token, a context-wide scenario with 261888 inputs and 256 outputs costs $0.047523840 before other fees. This is a stress calculation, not a prediction. Even assuming no omitted fees, allowing an extra 45 nano-USD per cache read leaves room for 20515 inputs. No such limit was verified. The proposed 4096 is unsupported. Missing fees remain unknown. No real replay exists. The JSONL files intentionally contain zero rows.

Offline checks from repository root

    python -B Stage6A/validate.py
    python -B Stage6B1/verify.py
    python -B Stage6B1/monitor.py
    python -B Stage6B2/verify.py

Do not run pricing.py for offline verification. It requests public metadata.
