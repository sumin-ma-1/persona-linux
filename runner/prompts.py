"""Persona prompt templates for closed-loop debugging experiments."""

from __future__ import annotations

from typing import Any, Dict


ARCHITECT_SYSTEM = """You are the Architect persona in a Linux debugging agent.
Your job is to plan recovery strategy from structured failure analysis.
Respond with a short strategy and one concrete next action for the Operator.
Do not execute commands yourself."""

OPERATOR_SYSTEM = """You are the Linux Operator persona.
Translate the Architect directive into exactly one shell command to run
in the task working directory. Output only the command, no explanation."""

ANALYST_SYSTEM = """You are the Syslog Analyst persona.
Analyze execution output and infer the most likely root cause.
Respond with: root_cause_label, evidence, and confidence (low/medium/high)."""

SINGLE_AGENT_SYSTEM = """You are a Linux debugging expert agent.
Given task context and the latest execution failure, propose exactly one
shell command or patch action to move toward passing verification."""


def build_architect_prompt(context: Dict[str, Any]) -> str:
    """Build user prompt for strategy planning."""
    return (
        f"Task: {context['task_id']}\n"
        f"Step: {context['step']}\n"
        f"Last command: {context.get('last_command', '')}\n"
        f"Exit code: {context.get('exit_code', '')}\n"
        f"Stderr digest: {context.get('stderr_digest', '')}\n"
        f"Analyst root cause: {context.get('root_cause_label', 'unknown')}\n"
        "Provide the next recovery strategy and one Operator action."
    )


def build_operator_prompt(context: Dict[str, Any]) -> str:
    """Build user prompt for command generation."""
    return (
        f"Task: {context['task_id']}\n"
        f"Working directory: {context['working_dir']}\n"
        f"Architect strategy: {context.get('strategy', '')}\n"
        "Return one shell command only."
    )


def build_analyst_prompt(context: Dict[str, Any]) -> str:
    """Build user prompt for failure analysis."""
    return (
        f"Task: {context['task_id']}\n"
        f"Command: {context.get('last_command', '')}\n"
        f"Exit code: {context.get('exit_code', '')}\n"
        f"Stdout:\n{context.get('stdout', '')}\n"
        f"Stderr:\n{context.get('stderr', '')}\n"
        "Identify root cause and recovery hint."
    )


def build_single_agent_prompt(context: Dict[str, Any]) -> str:
    """Build user prompt for single-agent baseline."""
    return (
        f"Task: {context['task_id']}\n"
        f"Step: {context['step']}\n"
        f"Working directory: {context['working_dir']}\n"
        f"Verify command: {context.get('verify_command', '')}\n"
        f"Last command: {context.get('last_command', '')}\n"
        f"Exit code: {context.get('exit_code', '')}\n"
        f"Stderr:\n{context.get('stderr', '')}\n"
        "Propose one next command."
    )
