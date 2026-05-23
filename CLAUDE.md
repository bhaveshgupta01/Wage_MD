# CLAUDE.md — living project context

> Update at minimum every 90 minutes. This is the context handed to every future
> session. If it drifts from reality, fix it (and note structural drift in DECISIONS.md).
> [SPEC.md](SPEC.md) is the source of truth; this file tracks *current state*.

## Project summary

WAGE.md is an autonomous multi-agent system that ingests US DOL PERM + H1B LCA salary
disclosures (federally verified), normalizes them across companies and role/level
taxonomies, autonomously investigates anomalies, and publishes a public, agent-discoverable
salary index to cited.md. The pitch: the DOL has the *real* salary numbers (every H1B
sponsor must legally disclose them); WAGE.md is the substrate future career/recruiting/
negotiation AIs will query. Solo 8-hour hackathon build (Datadog NYC), demo by 4:30 PM.

## Core principle (do not violate)

**Agentic, not a pipeline.** Three agents each run observe → decide → act loops via Gemini
function calling. Agents are NOT cron jobs — they *select* tools based on observed state.
If you find yourself writing a fixed sequence of steps for an agent, STOP and ask whether
it should be an agent decision instead.

## The three agents

- **Scout** — maintains corpus freshness. Decides which source (DOL FLAG / WARN / career
  pages) to poll next based on staleness, change probability, rate-limit budget. Tools:
  `check_source_freshness`, `fetch_source`, `validate_filings`, `commit_to_clickhouse`,
  `flag_anomaly`, `done`.
- **Investigator** — handles anomaly flags. Decides if a shift/WARN/new-company is real,
  suspicious, or noise; republishes briefs when warranted. Tools: `query_salary_distribution`,
  `query_warn_filings`, `compute_distribution_shift`, `fetch_filing_details`,
  `regenerate_company_brief`, `publish_to_senso`, `publish_anomaly_note`, `done`.
- **Counselor** — given a user offer, gathers evidence until confident, then ships a
  fully-cited negotiation report. Tools: `query_salary_distribution`, `query_peer_companies`,
  `query_warn_context`, `fetch_filing_details`, `query_role_distribution_broadened`,
  `generate_report`, `done`.

All three share one generic `run_agent(goal, tools, system_prompt, max_iterations=5)` in
`agent/src/core/agent_loop.py`. Build that FIRST, then specialize.

## Current layer states

Legend: ✅ done · 🚧 in progress · ⏳ planned

| Layer | State | Notes |
|---|---|---|
| Project skeleton | ✅ | dirs + stubs + root files + git committed v0.0-skeleton |
| Pre-flight checks | 🚧 | ClickHouse ✅, Gemini ✅ (key in nyu-clopud-hw2), Nimble key stored (fetch test pending), Senso 🚧 (key OK, CLI v0.11.0, org=LibralPanda; onboarding-skill install BLOCKED by auto-mode classifier — see PROGRESS), Lapdog ⏳ (brew install + dashboard) |
| Core infra (agent_loop, gemini/clickhouse/nimble clients, lapdog_setup) | ⏳ | |
| ClickHouse schema (tables + materialized view) | ⏳ | |
| DOL FLAG ingestion (downloader + parser) | ⏳ | |
| Scout agent + tools | ⏳ | |
| Title normalization (Gemini batch) | ⏳ | |
| WARN CA scraping | ⏳ | WA/NY are cut candidates |
| Investigator agent + tools | ⏳ | cut candidate if behind at hour 5 |
| Counselor agent + tools | ⏳ | |
| FastAPI server | ⏳ | |
| Next.js frontend (/, /company/[slug], /negotiate) | ⏳ | /about, /index are cut candidates |
| Senso publishing (or GH Pages fallback) | ⏳ | core dependency, not a sidecar |
| Briefs for top companies | ⏳ | target 5–10 published |
| Lapdog polish (name spans) | ⏳ | trace tree = proof of agency in demo |
| End-to-end demo test | ⏳ | |

## Tech stack

- Python 3.11+ (system python is 3.9.6 → use **uv** to provide the interpreter), FastAPI.
- ClickHouse Cloud free tier (analytical store; materialized view for percentile lookups).
- Gemini 2.5 Pro (normalization) + 2.5 Flash (agent loops, report generation).
- Nimble (scraping). Senso (publishing → cited.md; GH Pages fallback). Lapdog (LLM tracing).
- Next.js 14 App Router + Tailwind (server components query ClickHouse via FastAPI middleware).
- Node 25.x / npm 11.x present locally; brew + docker available.

## Critical conventions

- Branch per feature: `feat/dol-ingestion`, `feat/scout-agent`, `feat/investigator-agent`, …
- Commit format: `[layer] action — detail` (e.g. `[ingestion] add DOL FLAG quarterly downloader`).
- Milestone tags: `v0.1-ingestion`, `v0.2-agents`, `v0.3-publishing`, `v1.0-submission`.
- Secrets only in `.env.local` (gitignored); `.env.example` has placeholders.
- `max_iterations=5` hard limit on every agent loop.
- Every tool call → a deliberately-named Lapdog span (`tool.{name}`, `agent.{name}.iteration`).
- Pre-cache everything: the demo must not depend on live API calls during recording.
- The published cited.md pages are the product, not the frontend.
- When in doubt about scope, cut from the bottom of SPEC.md "Cut points".

## Known issues / gotchas

- Working directory path contains a space ("Wage MD") — quote paths in scripts.
- Filesystem is case-insensitive (macOS APFS) — avoid filenames differing only by case.
- System Python is 3.9; the agent backend targets 3.11+ via uv.

## Next planned task

Finish pre-flight: Senso publish test (need key; fall back to GitHub Pages IMMEDIATELY if it
fails), Lapdog install + dashboard verify, Nimble fetch test. Then on user go-ahead start
build-order #1 (core infra: agent_loop, clickhouse/gemini/nimble clients, lapdog_setup).
Credentials live in agent-root `.env.local` (gitignored): ClickHouse + Gemini + Nimble set.
