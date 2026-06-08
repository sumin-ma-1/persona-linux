"""Benchmark runner with baseline and proposed execution policies."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

from agents import build_agent
from logger import JsonlLogger
from policies import TaskSpec, run_baseline1, run_baseline2, run_proposed

SUPPORTED_MODES = ("baseline1", "baseline2", "proposed")


def load_tasks(config_path: Path) -> List[TaskSpec]:
    """Load benchmark tasks from JSON config."""
    payload = json.loads(config_path.read_text(encoding="utf-8"))
    tasks: List[TaskSpec] = []
    for item in payload.get("tasks", []):
        tasks.append(
            TaskSpec(
                task_id=item["task_id"],
                working_dir=item["working_dir"],
                initial_command=item["initial_command"],
                verify_command=item["verify_command"],
                fallback_commands=item.get("fallback_commands", []),
            )
        )
    return tasks


def run_task(
    *,
    mode: str,
    config_name: str,
    task: TaskSpec,
    max_steps: int,
    logger: JsonlLogger,
    agent_name: str,
) -> Dict[str, object]:
    """Dispatch one task to the selected policy."""
    agent = build_agent(agent_name, task.fallback_commands)

    if mode == "baseline1":
        return run_baseline1(agent, task, config_name, logger)
    if mode == "baseline2":
        return run_baseline2(agent, task, config_name, logger, max_steps)
    if mode == "proposed":
        return run_proposed(agent, task, config_name, logger, max_steps)

    raise ValueError(f"Unsupported mode: {mode}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run sandbox benchmark with policy modes.")
    parser.add_argument(
        "--config",
        default="bench/configs/minimal.json",
        help="Path to task config JSON.",
    )
    parser.add_argument(
        "--mode",
        choices=SUPPORTED_MODES,
        default="baseline2",
        help="Execution policy: baseline1, baseline2, or proposed.",
    )
    parser.add_argument(
        "--name",
        default="",
        help="Optional label for logs. Defaults to --mode value.",
    )
    parser.add_argument(
        "--agent",
        default="oracle",
        help="Agent backend (currently: oracle).",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=15,
        help="Maximum loop steps for baseline2 and proposed.",
    )
    parser.add_argument(
        "--output",
        default="results/raw/runs.jsonl",
        help="JSONL output path.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_name = args.name or args.mode
    tasks = load_tasks(Path(args.config))
    logger = JsonlLogger(Path(args.output))

    if not tasks:
        raise SystemExit("No tasks found in config file.")

    print(
        f"Running {len(tasks)} task(s) | mode={args.mode} | "
        f"agent={args.agent} | label={config_name}"
    )

    summary = []
    for task in tasks:
        result = run_task(
            mode=args.mode,
            config_name=config_name,
            task=task,
            max_steps=args.max_steps,
            logger=logger,
            agent_name=args.agent,
        )
        summary.append(result)
        print(
            f"- {task.task_id}: success={result['success']} "
            f"steps={result['steps_used']} wallclock={result['wallclock_sec']}s"
        )

    succeeded = sum(1 for item in summary if item["success"])
    print(f"Completed. TSR={succeeded}/{len(summary)}")


if __name__ == "__main__":
    main()
