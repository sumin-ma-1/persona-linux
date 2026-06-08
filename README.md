# Self-Correcting Linux Sandbox Agent

A research-oriented framework for building and evaluating a closed-loop debugging agent that interacts with a Linux sandbox using persona-based coordination.

## Overview

This project studies whether role decomposition and real execution feedback improve autonomous software debugging performance in Linux environments.

Core personas:

- **Architect**: plans goals, decomposes tasks, and decides strategy.
- **Linux Operator**: executes commands and applies patches in the sandbox.
- **Syslog Analyst**: monitors execution output and system logs to diagnose failures.

The system follows a closed loop:

1. **Action**: run command or patch in sandbox.
2. **Perception**: collect `stdout`, `stderr`, `exit_code`, and optional system logs.
3. **Reasoning**: infer root cause and choose next action.
4. **Loop**: repeat until success or step budget is exhausted.

## Research Configurations

Planned evaluation includes:

- **Baseline 1 (Vanilla One-shot)**: no loop, no role split.
- **Baseline 2 (Single-Agent Loop)**: iterative loop, no role split.
- **Baseline 3 (Multi-Persona Open-Loop)**: role split without sandbox feedback.
- **Proposed (Multi-Persona Closed-Loop)**: role split with sandbox feedback.

## Initial Project Layout

```text
persona-linux/
  bench/
    tasks/
    configs/
  runner/
  analysis/
  results/
    raw/
```

## Logging and Metrics

The evaluation pipeline is designed to compute:

- **Task Success Rate (TSR)**
- **Average Steps**
- **Token Cost**
- **Robustness on perturbation-heavy tasks**

Step-level logs should be stored in JSONL format and aggregated into summary CSV files.

## Research Positioning

Paper drafts (introduction, related work, etc.) are kept locally under `docs/drafts/` and are excluded from version control. See **[docs/README.md](docs/README.md)**.

| Dimension | Typical Prior Work | This Project |
| --- | --- | --- |
| Feedback | One-shot or app-level tests | Linux sandbox telemetry (`stderr`, system logs) |
| Architecture | Single agent or conversational multi-agent | Explicit Architect / Operator / Analyst personas |
| Failure scope | Repo bugs, unit tests | Compile, dependency, permission, service errors |
| Evaluation | Resolve rate / Pass@1 | TSR + steps + token cost + robustness (ablation-driven) |

## Quick Start

Run a minimal smoke benchmark:

```bash
python runner/execute.py --mode baseline2 --config bench/configs/minimal.json --output results/raw/runs.jsonl
```

Run benchmark tasks T1–T3 (requires Linux tools: `bash`, `gcc`, `make`):

```bash
# Single-agent loop (Baseline 2)
python runner/execute.py --mode baseline2 --config bench/configs/tasks_v1.json --agent oracle --output results/raw/baseline2.jsonl

# One-shot (Baseline 1)
python runner/execute.py --mode baseline1 --config bench/configs/tasks_v1.json --agent oracle --output results/raw/baseline1.jsonl

# Multi-persona closed-loop (Proposed)
python runner/execute.py --mode proposed --config bench/configs/tasks_v1.json --agent oracle --output results/raw/proposed.jsonl
```

Mode details: **[bench/configs/modes.md](bench/configs/modes.md)**

Expected behavior:

- The runner loads task definitions from JSON.
- Commands are executed through a sandbox wrapper.
- Step-level and run-level logs are appended to JSONL.

Then inspect the output file:

```bash
python -c "import pathlib; print(pathlib.Path('results/raw/runs.jsonl').read_text())"
```

## Status

This repository now includes a minimal runnable runner:

- `runner/execute.py` — CLI entrypoint with `baseline1`, `baseline2`, `proposed` modes
- `runner/policies.py` — execution policies per experiment configuration
- `runner/prompts.py` — English persona prompt templates
- `runner/agents.py` — agent backend interface (`oracle` for pipeline testing)
- `runner/sandbox.py` — command execution abstraction
- `runner/logger.py` — JSONL telemetry logging
- `bench/configs/minimal.json` — smoke-task configuration
- `bench/configs/tasks_v1.json` — T1–T3 benchmark configuration

Benchmark tasks T1–T3 are available under `bench/tasks/`. Next steps: LLM backend integration, Docker sandbox, and aggregate evaluation scripts under `analysis/`.
