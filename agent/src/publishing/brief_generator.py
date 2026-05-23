"""Company brief generation (Gemini 2.5 Flash), called by the Investigator.

Produces structured, agent-friendly markdown per company: TL;DR, Verified-by, role
breakdown table (p50/p75/p90 + sample size), location breakdown, recent context (WARN +
trend), citations (DOL case numbers linked to FLAG), last-updated. Every claim cited; no
marketing language (prompt in SPEC.md).

TODO(publishing): implement generate_brief(company, data).
"""
