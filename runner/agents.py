"""Agent backends for command proposal (oracle and future LLM integration)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Protocol

from prompts import (
    ARCHITECT_SYSTEM,
    ANALYST_SYSTEM,
    OPERATOR_SYSTEM,
    SINGLE_AGENT_SYSTEM,
    build_analyst_prompt,
    build_architect_prompt,
    build_operator_prompt,
    build_single_agent_prompt,
)


@dataclass
class AgentResponse:
    """Structured response from an agent persona."""

    content: str
    command: str
    patch_summary: str
    root_cause_label: str
    token_in: int
    token_out: int


class AgentBackend(Protocol):
    """Interface for persona-specific decision makers."""

    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        """Analyst persona: infer failure cause from execution output."""

    def plan(self, context: Dict[str, Any]) -> AgentResponse:
        """Architect persona: decide next recovery strategy."""

    def act(self, context: Dict[str, Any]) -> AgentResponse:
        """Operator persona: emit one shell command."""

    def single_step(self, context: Dict[str, Any]) -> AgentResponse:
        """Single-agent baseline: one-shot command proposal."""


def _estimate_tokens(text: str) -> int:
    """Rough token estimate used by mock backends."""
    return max(1, len(text) // 4)


class OracleAgent:
    """Deterministic agent that replays configured fallback commands.

    Useful for pipeline testing without an LLM API.
    """

    def __init__(self, fallback_commands: List[str]) -> None:
        self._commands = list(fallback_commands)
        self._cursor = 0

    def _next_command(self) -> str:
        if self._cursor >= len(self._commands):
            return ""
        command = self._commands[self._cursor]
        self._cursor += 1
        return command

    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        prompt = build_analyst_prompt(context)
        root = context.get("root_cause_label", "unknown_error")
        return AgentResponse(
            content=f"root_cause={root}",
            command="",
            patch_summary="analysis",
            root_cause_label=root,
            token_in=_estimate_tokens(ANALYST_SYSTEM + prompt),
            token_out=32,
        )

    def plan(self, context: Dict[str, Any]) -> AgentResponse:
        prompt = build_architect_prompt(context)
        strategy = f"address {context.get('root_cause_label', 'unknown_error')}"
        return AgentResponse(
            content=strategy,
            command="",
            patch_summary=strategy,
            root_cause_label=context.get("root_cause_label", "unknown_error"),
            token_in=_estimate_tokens(ARCHITECT_SYSTEM + prompt),
            token_out=48,
        )

    def act(self, context: Dict[str, Any]) -> AgentResponse:
        prompt = build_operator_prompt(context)
        command = self._next_command()
        return AgentResponse(
            content=command,
            command=command,
            patch_summary=f"execute: {command}" if command else "no-op",
            root_cause_label="none",
            token_in=_estimate_tokens(OPERATOR_SYSTEM + prompt),
            token_out=24,
        )

    def single_step(self, context: Dict[str, Any]) -> AgentResponse:
        prompt = build_single_agent_prompt(context)
        command = self._next_command()
        return AgentResponse(
            content=command,
            command=command,
            patch_summary=f"single-step: {command}" if command else "no-op",
            root_cause_label=context.get("root_cause_label", "unknown_error"),
            token_in=_estimate_tokens(SINGLE_AGENT_SYSTEM + prompt),
            token_out=32,
        )


def build_agent(agent_name: str, fallback_commands: List[str]) -> AgentBackend:
    """Factory for supported agent backends."""
    if agent_name == "oracle":
        return OracleAgent(fallback_commands)

    raise ValueError(
        f"Unsupported agent backend: {agent_name}. "
        "Supported values: oracle (LLM backends will be added next)."
    )
