"""Negotiation Counselor — produces the strongest defensible negotiation report.

Observe a user offer (company, role, level, location, base, YOE) → decide what data is
needed → act (percentiles, peer comps, WARN context, specific filings; broaden on thin
samples) → observe confidence → decide ship vs. fetch more → generate a fully-cited report.
Specializes run_agent with counselor_tools and the Counselor system prompt (see SPEC.md).
Every number must trace to a DOL case number or WARN filing.
"""
from src.core.agent_loop import run_agent  # noqa: F401

SYSTEM_PROMPT = "TODO: Negotiation Counselor system prompt (see SPEC.md)."


def run(offer: dict) -> dict:
    """Produce a negotiation report for the given offer."""
    raise NotImplementedError("Counselor not implemented in skeleton")
