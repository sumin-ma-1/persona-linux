"""Sandbox execution wrapper.

This module provides a small abstraction over command execution so the
orchestrator can later switch between local shell and Docker/container runtime.
"""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class SandboxResult:
    """Structured execution result."""

    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int


class SandboxExecutor:
    """Execute commands in a target working directory.

    The current implementation uses local shell execution as a placeholder.
    A Docker-backed implementation can replace `run()` without changing callers.
    """

    def __init__(self, working_dir: Path, timeout_sec: int = 60) -> None:
        self.working_dir = working_dir
        self.timeout_sec = timeout_sec

    def run(self, command: str, env: Optional[dict] = None) -> SandboxResult:
        """Execute one shell command and return structured output."""
        started = time.perf_counter()
        proc = subprocess.run(
            command,
            cwd=self.working_dir,
            shell=True,
            text=True,
            capture_output=True,
            timeout=self.timeout_sec,
            env=env,
        )
        duration_ms = int((time.perf_counter() - started) * 1000)
        return SandboxResult(
            command=command,
            exit_code=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            duration_ms=duration_ms,
        )

    def run_many(self, commands: List[str], env: Optional[dict] = None) -> List[SandboxResult]:
        """Execute commands sequentially and stop on first failure."""
        results: List[SandboxResult] = []
        for command in commands:
            result = self.run(command, env=env)
            results.append(result)
            if result.exit_code != 0:
                break
        return results

