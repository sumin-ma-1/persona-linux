"""Minimal benchmark runner for closed-loop experiments."""

from __future__ import annotations

import argparse
import json
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from logger import JsonlLogger, RunRecord, build_step_record, utc_now_iso
from sandbox import SandboxExecutor


@dataclass
class TaskSpec:
    """Task definition loaded from config."""

    task_id: str
    working_dir: str
    initial_command: str
    verify_command: str
    fallback_commands: List[str]


def load_tasks(config_path: Path) -> List[TaskSpec]:
    """Load tasks from JSON config."""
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


def digest_stderr(stderr: str, max_chars: int = 240) -> str:
    """Build a compact error digest for logs."""
    text = " ".join(stderr.strip().split())
    return text[:max_chars]


def infer_root_cause(stderr: str, exit_code: int) -> str:
    """A tiny heuristic labeler used as a placeholder."""
    low = stderr.lower()
    if exit_code == 0:
        return "none"
    if "permission denied" in low:
        return "permission_error"
    if "not found" in low or "no such file" in low:
        return "path_or_missing_dependency"
    if "undefined reference" in low:
        return "linker_error"
    if "syntax error" in low:
        return "syntax_error"
    return "unknown_error"


def run_task(
    *,
    config_name: str,
    task: TaskSpec,
    max_steps: int,
    logger: JsonlLogger,
) -> Dict[str, object]:
    """Execute one task with a simple closed-loop policy."""
    run_id = str(uuid.uuid4())
    started = time.perf_counter()
    total_tokens = 0

    executor = SandboxExecutor(working_dir=Path(task.working_dir))
    command_plan = [task.initial_command, *task.fallback_commands]

    steps_used = 0
    success = False

    for step, command in enumerate(command_plan[:max_steps], start=1):
        steps_used = step
        result = executor.run(command)
        root = infer_root_cause(result.stderr, result.exit_code)

        logger.write_step(
            build_step_record(
                run_id=run_id,
                config=config_name,
                task_id=task.task_id,
                step=step,
                persona="single",
                action_type="command",
                command=command,
                patch_summary="",
                exit_code=result.exit_code,
                stderr_digest=digest_stderr(result.stderr),
                root_cause_label=root,
                token_in=0,
                token_out=0,
                latency_ms=result.duration_ms,
            )
        )

        verify = executor.run(task.verify_command)
        logger.write_step(
            build_step_record(
                run_id=run_id,
                config=config_name,
                task_id=task.task_id,
                step=step,
                persona="analyst",
                action_type="analysis",
                command=task.verify_command,
                patch_summary="verification",
                exit_code=verify.exit_code,
                stderr_digest=digest_stderr(verify.stderr),
                root_cause_label=infer_root_cause(verify.stderr, verify.exit_code),
                token_in=0,
                token_out=0,
                latency_ms=verify.duration_ms,
            )
        )

        total_tokens += 0
        if verify.exit_code == 0:
            success = True
            break

    wallclock_sec = round(time.perf_counter() - started, 3)
    logger.write_run(
        RunRecord(
            run_id=run_id,
            config=config_name,
            task_id=task.task_id,
            success=success,
            steps_used=steps_used,
            total_tokens=total_tokens,
            wallclock_sec=wallclock_sec,
            timestamp=utc_now_iso(),
        )
    )
    return {
        "run_id": run_id,
        "task_id": task.task_id,
        "success": success,
        "steps_used": steps_used,
        "wallclock_sec": wallclock_sec,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run minimal sandbox benchmark.")
    parser.add_argument(
        "--config",
        default="bench/configs/minimal.json",
        help="Path to task config JSON.",
    )
    parser.add_argument(
        "--name",
        default="baseline2",
        help="Configuration label for logging (e.g., baseline2, proposed).",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=15,
        help="Maximum number of loop steps per task.",
    )
    parser.add_argument(
        "--output",
        default="results/raw/runs.jsonl",
        help="JSONL output path.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tasks = load_tasks(Path(args.config))
    logger = JsonlLogger(Path(args.output))

    if not tasks:
        raise SystemExit("No tasks found in config file.")

    print(f"Running {len(tasks)} task(s) with config '{args.name}'...")
    summary = []
    for task in tasks:
        result = run_task(
            config_name=args.name,
            task=task,
            max_steps=args.max_steps,
            logger=logger,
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

