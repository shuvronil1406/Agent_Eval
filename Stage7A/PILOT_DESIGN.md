# Conditional pilot | 7A

**Planning only.** There are 240 draft cells and zero launch-eligible cells. The preferred pair is M4/M5 on the same Qwen3.5 35B A3B revision, DeepInfra standard FP8, temperature 0, top_p 1, 256 combined output, no fallback. Only the reasoning enabled bit differs across conditions. No principal selection. Record effective mode separately. Unknown effective mode permits descriptive analysis by request only after independent approval.

## Ordered first unit

The protocol block is five levels for one configuration, task and trial. The smallest unit balanced across both requested modes and all levels contains two such blocks. Stop after this matched unit even if funds remain.

Order | Block | Task | Trial | Seed | Mode | Level
---|---|---|---|---|---|---
1 | 1 | C1-1 | 1 | 206 | M5 on | L4
2 | 1 | C1-1 | 1 | 206 | M5 on | L1
3 | 1 | C1-1 | 1 | 206 | M5 on | L2
4 | 1 | C1-1 | 1 | 206 | M5 on | L0
5 | 1 | C1-1 | 1 | 206 | M5 on | L3
6 | 2 | C1-1 | 1 | 206 | M4 off | L4
7 | 2 | C1-1 | 1 | 206 | M4 off | L1
8 | 2 | C1-1 | 1 | 206 | M4 off | L2
9 | 2 | C1-1 | 1 | 206 | M4 off | L0
10 | 2 | C1-1 | 1 | 206 | M4 off | L3

This tests feasibility within dimension C, variant 1 only. It supplies no cross-dimension evidence. Preflight the whole C1 bundle if possible. C1-4, C1-2 and C1-3 complete that quartet. The remaining order is A3, F1, B1, D2, E2 with four shuffled variants each. Only all 24 matched units deliver 40 cells per dimension and equal variant coverage. A six-dimension prefix is impossible before the final scenario under the frozen schedule. Do not reorder for convenience.

## Reproduction and matching

plan.py calls the accepted experiment.plan for an offline schedule only, mapping ordered reference/alternate placeholders to M4/M5. It never prepares or runs jobs. Python Random seed 20261217 + trial 1 = 20261218. Shuffle L0–L4, shuffle scenarios per dimension, sample dimensions per round, shuffle variants, sample configuration order for each variant and rotate the level permutation one position per variant modulo five. Archive actual position and UTC per attempt. Every fixed input is bound through the schedule, exact digest references and per-cell hashes. Source task hash and realized hash are distinct. The protocol binding uses the original specification, revised protocol and production source digest. No random provider seed assumed.

Reset browser and conversation for every cell. Feed only the public frame and accepted history to the unchanged instruction. Match initialization, environment seed, trial, version, prompt, provider and sampling across the ten cells. Divergent observations after actions are legitimate. Preserve every legal solution, independent evaluator, fixed parser and all structural restrictions. The 842001 QA seed is not the pilot seed. C1-1 is a persistent-cue control. Do not infer memory ability from it.

F1-1 was already exposed in a Stage 6 diagnostic. All ten F1-1 rows require new trajectories. No previous response becomes a pilot observation. The other 48 tasks receive no pilot rows. Screening's 18 second variants remain separate and unscheduled. Do not use them to tune coverage or expose held-out scenarios before primary collection.

## Eligibility gates

A new authorization must pin this manifest, dataset namespace, route, current canonical mapping and generation contract. Verify native usage, unambiguous pricing and containment, reviewed pilot admission rules, a separately tested multi-episode adapter and headroom. The previous live adapter is task-specific and closed. It cannot launch this manifest. No existing approval, test result or dashboard action enables execution. M5 browser behavior is a feasibility question for the first approved unit. No additional Qwen probe is required solely to repeat the blue-button evidence.
