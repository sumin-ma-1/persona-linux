"""JSONL logging utilities for benchmark execution."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def utc_now_iso() -> str:
    """Return current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


@dataclass
class StepRecord:
    """Structured per-step telemetry for one run."""

    run_id: str
    config: str
    task_id: str
    step: int
    persona: str
    action_type: str
    command: str
    patch_summary: str
    exit_code: int
    stderr_digest: str
    root_cause_label: str
    token_in: int
    token_out: int
    latency_ms: int
    timestamp: str


@dataclass
class RunRecord:
    """Final run-level summary."""

    run_id: str
    config: str
    task_id: str
    success: bool
    steps_used: int
    total_tokens: int
    wallclock_sec: float
    timestamp: str


class JsonlLogger:
    """Append-only JSONL logger for step and run records."""

    def __init__(self, output_file: Path) -> None:
        self.output_file = output_file
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

    def write_step(self, record: StepRecord) -> None:
        self._append(asdict(record))

    def write_run(self, record: RunRecord) -> None:
        self._append(asdict(record))

    def _append(self, payload: Dict[str, Any]) -> None:
        with self.output_file.open("a", encoding="utf-8") as fp:
            fp.write(json.dumps(payload, ensure_ascii=True) + "\n")


def build_step_record(
    *,
    run_id: str,
    config: str,
    task_id: str,
    step: int,
    persona: str,
    action_type: str,
    command: str,
    patch_summary: str,
    exit_code: int,
    stderr_digest: str,
    root_cause_label: str,
    token_in: int = 0,
    token_out: int = 0,
    latency_ms: int = 0,
    timestamp: Optional[str] = None,
) -> StepRecord:
    """Helper constructor to keep call sites concise."""
    return StepRecord(
        run_id=run_id,
        config=config,
        task_id=task_id,
        step=step,
        persona=persona,
        action_type=action_type,
        command=command,
        patch_summary=patch_summary,
        exit_code=exit_code,
        stderr_digest=stderr_digest,
        root_cause_label=root_cause_label,
        token_in=token_in,
        token_out=token_out,
        latency_ms=latency_ms,
        timestamp=timestamp or utc_now_iso(),
    )

