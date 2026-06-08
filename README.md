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

Full comparison with prior work, research questions, and success criteria:

**[docs/related-work-differentiation.md](docs/related-work-differentiation.md)**

| Dimension | Typical Prior Work | This Project |
| --- | --- | --- |
| Feedback | One-shot or app-level tests | Linux sandbox telemetry (`stderr`, system logs) |
| Architecture | Single agent or conversational multi-agent | Explicit Architect / Operator / Analyst personas |
| Failure scope | Repo bugs, unit tests | Compile, dependency, permission, service errors |
| Evaluation | Resolve rate / Pass@1 | TSR + steps + token cost + robustness (ablation-driven) |

## Quick Start

Run a minimal smoke benchmark:

```bash
python runner/execute.py --config bench/configs/minimal.json --name baseline2 --output results/raw/runs.jsonl
```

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

- `runner/execute.py` for orchestration and loop control
- `runner/sandbox.py` for command execution abstraction
- `runner/logger.py` for JSONL telemetry logging
- `bench/configs/minimal.json` for smoke-task configuration

Next steps are to add real benchmark tasks under `bench/tasks/`, integrate agent prompting, and add aggregate evaluation scripts under `analysis/`.
