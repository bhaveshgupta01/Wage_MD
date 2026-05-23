"""Investigator — handles anomaly flags and decides whether to republish.

Observe an anomaly (data shift / WARN filing / new company) → decide real vs. suspicious
vs. noise → act (query data, regenerate brief, publish via Senso, optional anomaly note) →
observe publish success → decide done/follow-up. Specializes run_agent with
investigator_tools and the Investigator system prompt (see SPEC.md). Conservative by design.
"""
from src.core.agent_loop import run_agent  # noqa: F401

SYSTEM_PROMPT = "TODO: Investigator system prompt (see SPEC.md)."


def run(anomaly: dict | None = None) -> dict:
    """Investigate a single anomaly (or scan open anomalies)."""
    raise NotImplementedError("Investigator not implemented in skeleton")


if __name__ == "__main__":
    run()
