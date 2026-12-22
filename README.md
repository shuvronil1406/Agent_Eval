# Agent_Eval research archive

## Start Here

Can an external controller remove redundant actions without cutting off necessary work? This repository records a browser-agent benchmark, its scripted checks, and a single completed Qwen3.5-35B-A3B principal trial. **720 assignments were attempted, 665 scored and 55 interrupted.** The other four principal model folders are planning material.

1. Clone the full repository and open [the findings](PrincipalResults/qwen3.5-35b-a3b/FINDINGS.md).
2. Double-click [REPORT.html](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) in the downloaded folder. Use a current desktop or mobile browser with local JavaScript enabled. Select a schedule row and step through its trace. GitHub's source view does not run the file.
3. Read [the team handover](TEAM_HANDOVER.md), [paper guide](PAPER_GUIDE.md) or [separate ChatGPT account guide](CHATGPT_START_HERE.md).

No API key, server or model download is needed. Use a short checkout path on Windows. The CLI expects Git and CPython 3.11 on PATH. The quick check uses only the standard library.

```powershell
git clone https://github.com/shuvronil1406/Agent_Eval.git
cd Agent_Eval
python -B handover/verify.py
python -B handover/history.py
```

Expect 720 attempted, 665 scored, 55 interrupted and 3,653 requests. The second command makes a temporary local checkout of the original freeze, restores historical line endings and checks eight guard dependencies. It needs a full Git history, temporary disk space and offline dependencies. For installation, offline wheels, browser testing and troubleshooting see [reproduction](handover/README.md). If historical verification fails on the current README, use the history command above. The original freeze pinned the old README.

## Research map

| Location | Purpose |
|---|---|
| [Benchmark_V2](Benchmark_V2/README.md) | Frozen tasks, scientific and execution protocols, scoring, scripted QA and V1 restoration |
| [Stage6A](Stage6A/README.md) and [Stage6B22](Stage6B22/README.md) | Provider integration, model registry and offline fixtures |
| [Stage7A](Stage7A/README.md) through [PilotResume211](PilotResume211/README.md) | Pilot schedule, recovery history and 240-position pilot |
| [TokenBudgetV1](TokenBudgetV1/README.md) | Separate 12-context sensitivity screen and principal allowance |
| [QwenResume591](QwenResume591/README.md) | Final worker snapshot and Qwen-only schedule |
| [PrincipalResults](PrincipalResults/README.md) | Report, records and statistical exports |
| [Project status](PROJECT_STATUS.md) and [publication notes](handover/PROVENANCE.md) | Historical decisions, exclusions and reproducibility limits |

Past prompts, admission limits and scripts document history. They grant no authority to collect data. Do not run the archived collection, discovery, dashboard server or settlement scripts as setup. Some contact providers or write evidence. The published quick start has no collection step.

## Original repository description

This repository brings together five related projects. Each project lives in
its own directory, and its Git history is preserved.

| Directory | Project |
| --- | --- |
| `ProjectCLG/` | Core benchmark and evaluation project |
| `GLM_results/` | GLM benchmark results |
| `Deepseek_results/` | DeepSeek benchmark results |
| `Gema_results/` | Gemma benchmark results |
| `ProjectCLG_frontend/` | Qwen benchmark frontend and results |
