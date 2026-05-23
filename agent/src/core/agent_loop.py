"""Generic agent loop — the foundation Scout, Investigator, and Counselor all share.

This is the FIRST thing to implement fully. Each agent is just this loop specialized with
a different tool set + system prompt. The loop is the observe -> decide -> act -> observe
cycle: Gemini decides (native function calling), we execute the chosen tool, feed the
result back, and repeat until the model calls done() / returns a final answer, or we hit
the hard iteration cap.

Design rules (see SPEC.md / DECISIONS.md):
  - Gemini native function calling drives tool selection. The loop never hard-codes a
    sequence of tool calls — that would make it a pipeline, not an agent.
  - max_iterations=5 is a hard safety cap. Exhaustion raises AgentLoopExhausted.
  - Every iteration and every tool call gets a deliberately-named Lapdog span. The trace
    tree is our visible proof of agency in the demo.

Skeleton status: signatures + control flow documented; bodies are TODO. Do not turn this
into a fixed step sequence.
"""
from __future__ import annotations

from typing import Any, Callable


class AgentLoopExhausted(Exception):
    """Raised when an agent hits max_iterations without reaching a final answer."""

    def __init__(self, goal: str, iterations: int):
        self.goal = goal
        self.iterations = iterations
        super().__init__(f"Agent exhausted {iterations} iterations without finishing: {goal!r}")


def run_agent(
    goal: str,
    tools: list[dict],
    system_prompt: str,
    tool_impls: dict[str, Callable[..., Any]],
    max_iterations: int = 5,
    agent_name: str = "agent",
) -> dict:
    """Run the generic observe -> decide -> act loop for one agent.

    Args:
        goal: the concrete objective for this run (appended to the system prompt).
        tools: Gemini function-calling declarations the model may choose from.
        system_prompt: the agent's role/strategy prompt (Scout/Investigator/Counselor).
        tool_impls: name -> callable mapping used to execute chosen tool calls.
        max_iterations: hard safety cap (default 5). Exhaustion raises AgentLoopExhausted.
        agent_name: used for span naming (agent.{agent_name}.iteration).

    Returns:
        {"status": "ok", "result": <final content>, "iterations": <n>}.

    Raises:
        AgentLoopExhausted: if no final answer within max_iterations.

    TODO(core): wire gemini_client.gemini_call + lapdog_setup.span; implement per the
    reference flow in SPEC.md "Generic agent loop". Each iteration opens an
    `agent.{agent_name}.iteration` span; each tool call opens a `tool.{name}` span.
    """
    raise NotImplementedError("run_agent not implemented in skeleton")
