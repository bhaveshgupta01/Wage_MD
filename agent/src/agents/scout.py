"""Ingestion Scout — keeps the salary corpus fresh.

Observe source freshness across DOL FLAG, WARN portals, career pages → decide which to
poll next (staleness x change-probability x rate budget) → act via Nimble → observe
results → decide: re-poll, flag to Investigator, or continue rotation. A specialization
of core.agent_loop.run_agent with scout_tools and the Scout system prompt (see SPEC.md).
"""
from src.core.agent_loop import run_agent  # noqa: F401

SYSTEM_PROMPT = "TODO: Ingestion Scout system prompt (see SPEC.md)."


def run() -> dict:
    """Run one Scout session."""
    raise NotImplementedError("Scout not implemented in skeleton")


if __name__ == "__main__":
    run()
