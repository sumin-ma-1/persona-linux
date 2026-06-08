# Related Work and Differentiation

This document summarizes how this project differs from prior work and defines what constitutes a successful research outcome.

## Research Questions

| ID | Research Question |
| --- | --- |
| **RQ1** | Does closed-loop sandbox feedback improve debugging outcomes beyond one-shot code generation? |
| **RQ2** | Does persona decomposition improve effectiveness and efficiency over a single-agent ReAct loop under the same step budget? |
| **RQ3** | Which Linux failure categories (compile, dependency, permission, service) benefit most from execution-grounded feedback? |
| **RQ4** | What is the cost-performance trade-off (TSR vs. steps, tokens, wall-clock) across system architectures? |

## Success Criteria (Pre-registered Targets)

| Metric | Target vs. Baseline 2 (Single-Agent Loop) | Interpretation |
| --- | --- | --- |
| **Task Success Rate (TSR)** | +15 percentage points or more | Autonomous recovery without human intervention |
| **Average Steps** | 20% reduction or more | Faster convergence to a fix |
| **Token Cost** | 10–20% reduction at equal or higher TSR | More efficient reasoning per successful run |
| **Robustness Score** | +20 percentage points on perturbation-heavy tasks | Resilience to dependency conflicts, permissions, and service failures |
| **Reproducibility** | Low variance across 3+ seeds per (config, task) | Results are stable, not cherry-picked |

## Comparison with Prior Work

| Dimension | Vanilla LLM / Vibe Coding | ReAct / Single-Agent Coding Agents (e.g., SWE-agent) | Multi-Agent Frameworks (e.g., MetaGPT, ChatDev) | Open-Source Coding Tools (e.g., Aider) | **This Project (Proposed)** |
| --- | --- | --- | --- | --- | --- |
| **Primary objective** | Generate a fix in one pass | Iteratively patch until tests pass | Simulate software team collaboration | Edit code with developer-in-the-loop | Autonomously debug Linux systems via closed-loop execution |
| **Execution environment** | None (offline reasoning) | Repo + test harness (often app-level) | Mostly conversational / simulated | Local repo, optional test run | **Linux sandbox** with real CLI, build, and service commands |
| **Feedback signal** | None after generation | Test output, linter, issue description | Inter-agent dialogue | Diff context + optional test stderr | **`stdout`/`stderr`/`exit_code` + system logs** (`journalctl`, `dmesg`) |
| **Role architecture** | Single model, no roles | Single agent, implicit roles | Multiple agents by job title | Single assistant | **Explicit personas**: Architect, Operator, Analyst |
| **Loop type** | Open-loop (one-shot) | Closed-loop (action–observation) | Open-loop or weakly grounded | Semi-closed (user may intervene) | **Closed-loop with structured perception** |
| **Failure scope** | Syntax / logic errors | SWE-bench-style bug fixes | Design and planning tasks | General code edits | **Ops-level failures**: linker errors, package conflicts, permissions, service startup |
| **Evaluation focus** | Pass@1 on static tasks | Resolve rate on benchmark issues | Qualitative team output | Developer productivity | **TSR + steps + token cost + robustness** (engineering controllability) |
| **Telemetry / reproducibility** | Minimal logging | Run logs, patch history | Conversation transcripts | Session history | **Step-level JSONL** with root-cause labels and run-level aggregates |
| **Ablation design** | N/A (baseline only) | Loop vs. no-loop (implicit) | Rarely isolates sandbox feedback | N/A | **Four-way ablation**: one-shot, single-loop, multi open-loop, multi closed-loop |

## Positioning Statement (for Introduction / Related Work)

Prior coding-agent research primarily optimizes **patch correctness on repository-level benchmarks**. Tooling such as SWE-agent and Aider demonstrates that iterative feedback improves outcomes, but evaluation is often centered on application bugs and test suites rather than **low-level Linux operational failures**.

Multi-agent frameworks explore role specialization through dialogue, yet many designs remain **open-loop**: agents reason about fixes without grounding decisions in live system telemetry.

This project contributes a **Linux-specialized, execution-grounded, persona-decomposed closed-loop architecture** and evaluates it with ablations that isolate:

1. the value of iterative feedback (Baseline 1 vs. 2),
2. the value of role decomposition (Baseline 2 vs. Proposed), and
3. the value of sandbox interaction (Baseline 3 vs. Proposed).

The central claim is not that a larger model solves more bugs, but that **system architecture—persona separation plus real execution perception—makes autonomous Linux debugging more controllable in success rate, cost, and robustness**.

## Suggested Related Work Categories (for Literature Review)

| Category | Representative Directions | Gap This Project Addresses |
| --- | --- | --- |
| **LLM code generation** | Codex, Code Llama, general code completion | No execution loop; no ops-level failure handling |
| **Autonomous software engineering** | SWE-bench, SWE-agent, Agentless | Focus on repo bugs; limited Linux sysadmin/infra scope |
| **ReAct / tool-use agents** | ReAct, tool-augmented LLM agents | Single-agent; feedback often limited to app-level tests |
| **Multi-agent collaboration** | MetaGPT, ChatDev, CAMEL | Collaboration via dialogue; weak system telemetry grounding |
| **DevOps / shell agents** | ShellGPT, command-generation assistants | Command suggestion without structured multi-persona recovery loop |
| **Program repair** | APR benchmarks, test-driven repair | Compile/test-centric; less emphasis on service and permission failures |

## One-Sentence Differentiators (Paper-Ready)

Use these as bullet contributions in the Evaluation or Contribution section:

1. We propose a **closed-loop Linux sandbox agent** that grounds debugging decisions in real execution telemetry rather than offline code generation alone.
2. We introduce a **three-persona workflow** (Architect, Operator, Analyst) and show through ablation that role decomposition improves both success rate and token efficiency over a single-agent loop.
3. We define a **Linux failure-mode benchmark** spanning compile, dependency, permission, and service errors—beyond typical SWE-bench task distributions.
4. We release a **structured step-level telemetry schema** (JSONL) enabling reproducible analysis of failure causes, recovery paths, and cost-performance trade-offs.
