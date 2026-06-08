"""Execution policies for baseline and proposed experiment configurations."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from agents import AgentBackend, AgentResponse
from logger import JsonlLogger, RunRecord, build_step_record, utc_now_iso
from sandbox import SandboxExecutor, SandboxResult


@dataclass
class TaskSpec:
    """Task definition loaded from benchmark config."""

    task_id: str
    working_dir: str
    initial_command: str
    verify_command: str
    fallback_commands: List[str]


def digest_stderr(stderr: str, max_chars: int = 240) -> str:
    """Build a compact stderr digest for logging."""
    text = " ".join(stderr.strip().split())
    return text[:max_chars]


def infer_root_cause(stderr: str, exit_code: int) -> str:
    """Heuristic root-cause labeler used before LLM analysis is wired in."""
    if exit_code == 0:
        return "none"
    low = stderr.lower()
    if "permission denied" in low:
        return "permission_error"
    if "not found" in low or "no such file" in low:
        return "path_or_missing_dependency"
    if "undefined reference" in low:
        return "linker_error"
    if "implicit declaration" in low or "error:" in low:
        return "compile_error"
    if "no rule to make target" in low:
        return "makefile_error"
    return "unknown_error"


@dataclass
class StepContext:
    """Mutable state shared across one debugging loop."""

    run_id: str
    config_name: str
    task: TaskSpec
    step: int
    executor: SandboxExecutor
    logger: JsonlLogger
    total_tokens: int
    last_result: Optional[SandboxResult] = None
    last_analysis: Optional[AgentResponse] = None
    last_plan: Optional[AgentResponse] = None

    def base_context(self) -> Dict[str, Any]:
        """Common prompt context for all personas."""
        result = self.last_result
        return {
            "task_id": self.task.task_id,
            "working_dir": self.task.working_dir,
            "verify_command": self.task.verify_command,
            "step": self.step,
            "last_command": result.command if result else self.task.initial_command,
            "exit_code": result.exit_code if result else -1,
            "stdout": result.stdout if result else "",
            "stderr": result.stderr if result else "",
            "stderr_digest": digest_stderr(result.stderr if result else ""),
            "root_cause_label": infer_root_cause(
                result.stderr if result else "",
                result.exit_code if result else -1,
            ),
            "strategy": self.last_plan.content if self.last_plan else "",
        }

    def log_tokens(self, response: AgentResponse) -> None:
        self.total_tokens += response.token_in + response.token_out

    def log_persona(
        self,
        *,
        persona: str,
        action_type: str,
        command: str,
        patch_summary: str,
        exit_code: int,
        stderr: str,
        root_cause_label: str,
        token_in: int,
        token_out: int,
        latency_ms: int = 0,
    ) -> None:
        self.logger.write_step(
            build_step_record(
                run_id=self.run_id,
                config=self.config_name,
                task_id=self.task.task_id,
                step=self.step,
                persona=persona,
                action_type=action_type,
                command=command,
                patch_summary=patch_summary,
                exit_code=exit_code,
                stderr_digest=digest_stderr(stderr),
                root_cause_label=root_cause_label,
                token_in=token_in,
                token_out=token_out,
                latency_ms=latency_ms,
            )
        )

    def execute_command(self, command: str, persona: str, patch_summary: str) -> SandboxResult:
        """Run one shell command and emit an operator/single step log."""
        if not command:
            return SandboxResult(command="", exit_code=0, stdout="", stderr="", duration_ms=0)

        result = self.executor.run(command)
        self.last_result = result
        self.log_persona(
            persona=persona,
            action_type="command",
            command=command,
            patch_summary=patch_summary,
            exit_code=result.exit_code,
            stderr=result.stderr,
            root_cause_label=infer_root_cause(result.stderr, result.exit_code),
            token_in=0,
            token_out=0,
            latency_ms=result.duration_ms,
        )
        return result

    def verify(self) -> SandboxResult:
        """Run task verifier and emit analyst verification log."""
        result = self.executor.run(self.task.verify_command)
        self.log_persona(
            persona="analyst",
            action_type="analysis",
            command=self.task.verify_command,
            patch_summary="verification",
            exit_code=result.exit_code,
            stderr=result.stderr,
            root_cause_label=infer_root_cause(result.stderr, result.exit_code),
            token_in=0,
            token_out=0,
            latency_ms=result.duration_ms,
        )
        return result


def finalize_run(ctx: StepContext, *, success: bool, steps_used: int, started: float) -> Dict[str, Any]:
    """Write run summary and return result payload."""
    wallclock_sec = round(time.perf_counter() - started, 3)
    ctx.logger.write_run(
        RunRecord(
            run_id=ctx.run_id,
            config=ctx.config_name,
            task_id=ctx.task.task_id,
            success=success,
            steps_used=steps_used,
            total_tokens=ctx.total_tokens,
            wallclock_sec=wallclock_sec,
            timestamp=utc_now_iso(),
        )
    )
    return {
        "run_id": ctx.run_id,
        "task_id": ctx.task.task_id,
        "success": success,
        "steps_used": steps_used,
        "wallclock_sec": wallclock_sec,
    }


def run_baseline1(agent: AgentBackend, task: TaskSpec, config_name: str, logger: JsonlLogger) -> Dict[str, Any]:
    """One-shot baseline: probe failure, propose one fix, verify once."""
    started = time.perf_counter()
    ctx = StepContext(
        run_id=str(uuid.uuid4()),
        config_name=config_name,
        task=task,
        step=1,
        executor=SandboxExecutor(working_dir=Path(task.working_dir)),
        logger=logger,
        total_tokens=0,
    )

    ctx.execute_command(task.initial_command, persona="single", patch_summary="initial probe")
    proposal = agent.single_step(ctx.base_context())
    ctx.log_tokens(proposal)
    ctx.log_persona(
        persona="single",
        action_type="patch",
        command=proposal.command,
        patch_summary=proposal.patch_summary,
        exit_code=0 if proposal.command else 1,
        stderr="",
        root_cause_label=proposal.root_cause_label,
        token_in=proposal.token_in,
        token_out=proposal.token_out,
    )

    if proposal.command:
        ctx.execute_command(proposal.command, persona="single", patch_summary=proposal.patch_summary)

    success = ctx.verify().exit_code == 0
    return finalize_run(ctx, success=success, steps_used=1, started=started)


def run_baseline2(
    agent: AgentBackend,
    task: TaskSpec,
    config_name: str,
    logger: JsonlLogger,
    max_steps: int,
) -> Dict[str, Any]:
    """Single-agent closed loop without persona decomposition."""
    started = time.perf_counter()
    ctx = StepContext(
        run_id=str(uuid.uuid4()),
        config_name=config_name,
        task=task,
        step=0,
        executor=SandboxExecutor(working_dir=Path(task.working_dir)),
        logger=logger,
        total_tokens=0,
    )

    ctx.execute_command(task.initial_command, persona="single", patch_summary="initial probe")
    success = False

    for step in range(1, max_steps + 1):
        ctx.step = step
        if ctx.verify().exit_code == 0:
            success = True
            break

        proposal = agent.single_step(ctx.base_context())
        ctx.log_tokens(proposal)
        ctx.log_persona(
            persona="single",
            action_type="patch",
            command=proposal.command,
            patch_summary=proposal.patch_summary,
            exit_code=0 if proposal.command else 1,
            stderr="",
            root_cause_label=proposal.root_cause_label,
            token_in=proposal.token_in,
            token_out=proposal.token_out,
        )

        if not proposal.command:
            break

        ctx.execute_command(proposal.command, persona="single", patch_summary=proposal.patch_summary)

    if not success:
        success = ctx.verify().exit_code == 0

    return finalize_run(ctx, success=success, steps_used=ctx.step, started=started)


def run_proposed(
    agent: AgentBackend,
    task: TaskSpec,
    config_name: str,
    logger: JsonlLogger,
    max_steps: int,
) -> Dict[str, Any]:
    """Multi-persona closed loop: Analyst -> Architect -> Operator."""
    started = time.perf_counter()
    ctx = StepContext(
        run_id=str(uuid.uuid4()),
        config_name=config_name,
        task=task,
        step=0,
        executor=SandboxExecutor(working_dir=Path(task.working_dir)),
        logger=logger,
        total_tokens=0,
    )

    ctx.execute_command(task.initial_command, persona="operator", patch_summary="initial probe")
    success = False

    for step in range(1, max_steps + 1):
        ctx.step = step
        if ctx.verify().exit_code == 0:
            success = True
            break

        analysis = agent.analyze(ctx.base_context())
        ctx.last_analysis = analysis
        ctx.log_tokens(analysis)
        ctx.log_persona(
            persona="analyst",
            action_type="analysis",
            command="",
            patch_summary=analysis.content,
            exit_code=0,
            stderr="",
            root_cause_label=analysis.root_cause_label,
            token_in=analysis.token_in,
            token_out=analysis.token_out,
        )

        plan = agent.plan(ctx.base_context())
        ctx.last_plan = plan
        ctx.log_tokens(plan)
        ctx.log_persona(
            persona="architect",
            action_type="patch",
            command="",
            patch_summary=plan.patch_summary,
            exit_code=0,
            stderr="",
            root_cause_label=plan.root_cause_label,
            token_in=plan.token_in,
            token_out=plan.token_out,
        )

        action = agent.act(ctx.base_context())
        ctx.log_tokens(action)
        if not action.command:
            break

        ctx.execute_command(action.command, persona="operator", patch_summary=action.patch_summary)

    if not success:
        success = ctx.verify().exit_code == 0

    return finalize_run(ctx, success=success, steps_used=ctx.step, started=started)
