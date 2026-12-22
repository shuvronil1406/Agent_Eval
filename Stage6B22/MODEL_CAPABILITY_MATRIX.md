# Route comparison | 6B.2.2
USD per million tokens. A star marks the diagnostic preference. Uptime covers 30 minutes. Unknown values appear as None. Status is the raw gateway code. Only status 0 is considered. All routes remain unverified for execution.

## [GPT-OSS](https://huggingface.co/openai/gpt-oss-20b) | 20.91B / 3.61 active B
[Architecture](https://huggingface.co/openai/gpt-oss-20b/blob/main/config.json) Â· [Endpoints](https://openrouter.ai/api/v1/models/openai/gpt-oss-20b/endpoints) Â· 2026-12-18T05:38:13.286946+00:00 Â· {'M1': 'low'}

Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field
---|---|---|---|---|---|---|---|---|---|---
Darkbloom | darkbloom/fp4 | fp4 | 0 | 100 | 131072 | 117964 | 0.017000000 | 0.085000000 | 0.0085000000 | True
AkashML | akashml/fp4 | fp4 | 0 | 100 | 131072 | 117964 | 0.018000000 | 0.09000000 | 0.009000000 | True
DeepInfra | deepinfra/bf16/flex | bf16 | 0 | None | 131072 | 117964 | 0.024000000 | 0.112000000 | 0.012000000 | True
CoreWeave | coreweave/fp4 | fp4 | 0 | 100 | 131072 | 117964 | 0.03000000 | 0.13000000 | 0.03000000 | True
DeepInfra | deepinfra/bf16 â˜… | bf16 | 0 | 100 | 131072 | 117964 | 0.03000000 | 0.14000000 | 0.015000000 | True
Parasail | parasail/fp4 | fp4 | 0 | 100 | 131072 | 117964 | 0.03000000 | 0.15000000 | 0.02000000 | True
SiliconFlow | siliconflow/fp8 | fp8 | 0 | 100 | 131072 | 8192 | 0.04000000 | 0.18000000 | None | True
Amazon Bedrock | amazon-bedrock | unknown | 0 | 100 | 131072 | 117964 | 0.07000000 | 0.3000000 | None | True
Amazon Bedrock | amazon-bedrock/eu-west-1 | unknown | 0 | None | 131072 | 117964 | 0.08000000 | 0.35000000 | None | True
Groq | groq | unknown | 0 | 100 | 131072 | 65536 | 0.17000000 | 0.36000000 | 0.09000000 | True
PrimeIntellect | primeintellect/fp4 | fp4 | 0 | 100 | 131072 | 32768 | 0.2000000 | 0.3000000 | 0.18000000 | True

## [Gemma 4](https://huggingface.co/google/gemma-4-26B-A4B-it) | 25.2B / 3.8 active B
[Architecture](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json) Â· [Endpoints](https://openrouter.ai/api/v1/models/google/gemma-4-26b-a4b-it/endpoints) Â· 2026-12-18T05:38:13.536191+00:00 Â· {'M2': 'off', 'M3': 'on'}

Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field
---|---|---|---|---|---|---|---|---|---|---
Darkbloom | darkbloom/int4 | int4 | 0 | 100 | 262144 | 235929 | 0.032878000000 | 0.120553000000 | 0.009225000000 | True
Chutes | chutes/fp4 | fp4 | 0 | 100 | 262144 | 65536 | 0.04000000 | 0.146000000 | 0.0108000000 | True
Io Net | io-net/fp8 | fp8 | 0 | 100 | 262142 | 32768 | 0.06000000 | 0.26000000 | 0.03000000 | True
AkashML | akashml/fp4 | fp4 | 0 | 100 | 131072 | 117964 | 0.07000000 | 0.24000000 | 0.046000000 | True
DeepInfra | deepinfra/fp8 â˜… | fp8 | 0 | 100 | 262144 | 16384 | 0.07000000 | 0.34000000 | None | True
NextBit | nextbit/fp4 | fp4 | 0 | 100 | 262144 | 235929 | 0.0765000000 | 0.2295000000 | 0.03825000000 | True
Makora | makora | unknown | 0 | 100 | 262144 | 128000 | 0.08000000 | 0.22000000 | 0.045000000 | True
PrimeIntellect | primeintellect/bf16 | bf16 | 0 | 100 | 262144 | 32768 | 0.098000000 | 0.351000000 | 0.049000000 | True
CoreWeave | coreweave/bf16 | bf16 | 0 | 100 | 262144 | 235929 | 0.1000000 | 0.3000000 | 0.05000000 | True
Cloudflare | cloudflare | unknown | 0 | 100 | 256000 | 230400 | 0.1000000 | 0.3000000 | 0.05000000 | True
Amazon Bedrock | amazon-bedrock/us-east-2 | unknown | 0 | 100 | 262144 | 235929 | 0.13000000 | 0.4000000 | None | True
Parasail | parasail/bf16 | bf16 | 0 | 100 | 262144 | 235929 | 0.13000000 | 0.4000000 | 0.05000000 | True
SiliconFlow | siliconflow/fp8 | fp8 | 0 | 100 | 262144 | 235929 | 0.14000000 | 0.4000000 | 0.05000000 | True
Google | google-vertex/global | unknown | 0 | 100 | 262144 | 32768 | 0.15000000 | 0.6000000 | None | True

## [Qwen3.5](https://huggingface.co/Qwen/Qwen3.5-35B-A3B) | 35B / 3 active B
[Architecture](https://huggingface.co/Qwen/Qwen3.5-35B-A3B/blob/main/config.json) Â· [Endpoints](https://openrouter.ai/api/v1/models/qwen/qwen3.5-35b-a3b/endpoints) Â· 2026-12-18T05:38:13.805487+00:00 Â· {'M4': 'off', 'M5': 'on'}

Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field
---|---|---|---|---|---|---|---|---|---|---
Darkbloom | darkbloom/fp4 | fp4 | 0 | 100 | 262144 | 131072 | 0.065000000 | 0.75000000 | 0.0325000000 | True
DeepInfra | deepinfra/fp8/flex | fp8 | 0 | None | 262144 | 81920 | 0.112000000 | 0.8000000 | 0.04000000 | True
DeepInfra | deepinfra/fp8 â˜… | fp8 | 0 | 100 | 262144 | 81920 | 0.14000000 | 1.000000 | 0.05000000 | True
Parasail | parasail/fp8 | fp8 | 0 | 100 | 262144 | 235929 | 0.15000000 | 1.000000 | 0.05000000 | True
Alibaba | alibaba | unknown | 0 | 100 | 262144 | 65536 | 0.1625000000 | 1.3000000 | None | True
SiliconFlow | siliconflow/fp8 | fp8 | -2 | 100 | 262144 | 235929 | 0.24000000 | 1.8000000 | 0.15000000 | True

## [Qwen3](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507) | 30.5B / 3.3 active B
[Architecture](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507/blob/main/config.json) Â· [Endpoints](https://openrouter.ai/api/v1/models/qwen/qwen3-30b-a3b-instruct-2507/endpoints) Â· 2026-12-18T05:38:14.174415+00:00 Â· {'M6': 'native'}

Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field
---|---|---|---|---|---|---|---|---|---|---
SiliconFlow | siliconflow/fp8 | fp8 | 0 | 100 | 262144 | 235929 | 0.09000000 | 0.3000000 | None | False
Nebius | nebius/fp8 â˜… | fp8 | 0 | 100 | 262144 | 235929 | 0.1000000 | 0.3000000 | 0.1000000 | False

## [DeepSeek V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) | 685B / unknown active B
[Architecture](https://huggingface.co/deepseek-ai/DeepSeek-V3.2/blob/main/config.json) Â· [Endpoints](https://openrouter.ai/api/v1/models/deepseek/deepseek-v3.2/endpoints) Â· 2026-12-18T05:38:14.481242+00:00 Â· {'M7': 'off', 'M8': 'on'}

Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field
---|---|---|---|---|---|---|---|---|---|---
SiliconFlow | siliconflow/fp8 | fp8 | 0 | 100 | 163840 | 147456 | 0.259000000 | 0.8000000 | 0.14000000 | True
DeepInfra | deepinfra/fp4 â˜… | fp4 | 0 | 100 | 163840 | 147456 | 0.26000000 | 0.38000000 | 0.13000000 | True
Baidu | baidu/fp8 | fp8 | 0 | None | 131072 | 65536 | 0.28000000 | 0.42000000 | 0.028000000 | True
Featherless | featherless/fp8 | fp8 | 0 | 100 | 131072 | 32768 | 0.63000000 | 1.12000000 | 0.07000000 | True