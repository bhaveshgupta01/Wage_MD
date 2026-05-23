# DECISIONS.md — architectural decision log

Each entry: decision · rationale · alternatives considered. Helps future sessions
understand WHY things are the way they are.

---

## D1 — Three autonomous agents, not a pipeline
**Decision:** Build Scout, Investigator, and Counselor as observe→decide→act loops over
Gemini function calling, rather than a fixed ETL pipeline with scheduled steps.
**Rationale:** Autonomy is 20% of judging and the core differentiator vs. "just another
chatbot demo." Agents that *select* tools based on observed state produce a Lapdog trace
tree that visibly proves agency.
**Alternatives:** (a) Cron-driven pipeline — simpler but not agentic, fails the core
criterion. (b) Single mega-agent — harder to demo distinct decision-making and muddies the
trace tree. Rejected both.

## D2 — One generic `run_agent()` shared by all three agents
**Decision:** Implement a single `run_agent(goal, tools, system_prompt, max_iterations=5)`
in `core/agent_loop.py`; specialize per agent only via tools + system prompt.
**Rationale:** Shared loop = shared Lapdog instrumentation, one place to enforce the
iteration cap, less code to maintain in an 8-hour build.
**Alternatives:** Three bespoke loops — more duplication, inconsistent tracing. Rejected.

## D3 — `max_iterations=5` hard safety cap
**Decision:** Every agent loop is capped at 5 iterations; exhaustion raises
`AgentLoopExhausted` and is logged clearly.
**Rationale:** Prevents runaway loops/cost during a live-ish demo; bounds latency.
**Alternatives:** Unbounded with cost ceiling — riskier under demo pressure. Rejected.

## D4 — ClickHouse Cloud (free tier) as the analytical store
**Decision:** Use ClickHouse Cloud free tier with a MergeTree `filings` table + an
AggregatingMergeTree materialized view for percentile lookups.
**Rationale:** Fastest setup, sub-100ms percentile queries over millions of rows, and
`quantileState` aggregation fits the percentile use case directly. Sponsor tool (counts
toward Tool Use criterion).
**Alternatives:** Postgres + percentile_cont (slower at scale, not a sponsor tool);
DuckDB local (no managed/public story). Rejected.

## D5 — Gemini 2.5 Pro for normalization, 2.5 Flash for agent loops + reports
**Decision:** Split models by task: Pro for title/level classification accuracy, Flash for
the high-frequency agent loops and report generation.
**Rationale:** Normalization quality drives data trust; loops/reports need speed + cost
efficiency. Matches SPEC.md.
**Alternatives:** Pro everywhere (too slow/expensive for loops); Flash everywhere (weaker
classification). Rejected.

## D6 — Senso primary, GitHub Pages fallback for publishing
**Decision:** Treat Senso as a core dependency for publishing cited.md pages; keep a
GitHub Pages fallback (`/companies/{company}.md` in a public repo) ready by hour 1.
**Rationale:** The published cited.md pages ARE the product. Senso prize wording allows
"cited.md (or another public destination)," so the fallback still satisfies the prize.
De-risks the most demo-critical layer.
**Alternatives:** Frontend-only (no public, agent-discoverable artifact — weakens the
thesis). Rejected.

## D7 — uv to provide Python 3.11+ despite system Python 3.9.6
**Decision:** Target Python 3.11+ in `agent/pyproject.toml` and use `uv` (already installed)
to provision the interpreter and manage the venv.
**Rationale:** System python is 3.9.6; SPEC.md requires 3.11+. uv installs/pins Python
quickly without touching the system interpreter.
**Alternatives:** pyenv (slower setup), downgrade target to 3.9 (loses 3.11 typing/features
and diverges from SPEC). Rejected.

## D8 — Canonical SPEC.md extracted from the kickoff document
**Decision:** The original attachment bundled SPEC.md (Artifact 1) with a kickoff prompt
and a parallel-work guide. Extracted Artifact 1's content into a standalone `SPEC.md` as
the repo's source of truth; the kickoff/parallel-work meta-content was internalized, not
committed.
**Rationale:** SPEC.md should be the clean, canonical spec referenced by code and docs;
meta-instructions about the build session don't belong in the repo. (Filesystem is
case-insensitive, so `spec.md`/`SPEC.md` are the same file — it was renamed in place.)
**Alternatives:** Keep the full bundle as SPEC.md — clutters the source of truth. Rejected.
