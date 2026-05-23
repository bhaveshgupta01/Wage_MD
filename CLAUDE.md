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
| Pre-flight checks | ✅ | ClickHouse ✅, Gemini ✅ (key in nyu-clopud-hw2), Nimble key stored (fetch test pending), Senso ✅ PUBLISHED LIVE to cited.md, Lapdog ✅ (collector on :8126) |
| Core infra (run_agent, gemini/clickhouse/nimble clients, lapdog_setup) | ✅ | echo agent passes; spans → Lapdog :8126 |
| ClickHouse schema (tables + materialized view) | ✅ | 6 tables + salary_distributions MV live |
| DOL FLAG ingestion (downloader + parser) | ✅ | 13,435 real filings (PERM FY2026Q2 + LCA FY2025Q1) via Nimble base64 |
| Scout agent + tools | ✅ | tested: real freshness→fetch WARN→validate→commit→flag |
| Title normalization (Gemini batch) | ✅ | 62% of 13,435 leveled; MV populated |
| WARN CA scraping | ✅ | 1,428 CA notices via Nimble (Amazon 6,975 / Meta 880) |
| Investigator agent + tools | ✅ | tested: Amazon WARN→regen brief→published to cited.md |
| Counselor agent + tools | ✅ | tested: broadens thin sample, cites real cases, $300k rec |
| FastAPI server | ✅ | /health /companies /company/{slug} /negotiate /investigate /index |
| Next.js frontend (/, /company/[slug], /negotiate, /index, /about) | ✅ | builds clean; wired to API |
| Senso publishing | ✅ | per-company cited.md briefs (no GH Pages fallback needed) |
| Briefs for top companies | 🚧 | re-publishing with per-company URLs |
| Lapdog polish (name spans) | ✅ | deliberate span tree throughout |
| End-to-end demo test | 🚧 | both agent beats verified; full make-demo pass pending |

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

## Live artifacts

- **First cited.md page (pre-flight):** https://cited.md/article/wage-md-dol-verified-salary-data-for-us-tech-companies
  (content_id 59ada22d-7dbf-4649-aa4a-843eeb86eaaa). Methodology overview; per-company briefs come later.
- **Senso org:** LibralPanda (demo-only, user-authorized to publish WAGE.md content). GEO question
  prompt_id 55ffd39a-1542-4dde-9995-cf6dc30b6e1b.
- **Lapdog collector:** http://127.0.0.1:8126 (dashboard: lapdog.datadoghq.com).

## Known issues / gotchas

- Working directory path contains a space ("Wage MD") — quote paths in scripts.
- Filesystem is case-insensitive (macOS APFS) — avoid filenames differing only by case.
- System Python is 3.9; the agent backend targets 3.11+ via uv.
- **Senso publishing prerequisites:** (1) `.claude/settings.local.json` allows `Bash(senso:*)` so the
  CLI isn't blocked by the auto-mode classifier (destructive senso cmds denied there); (2) org must have
  generation enabled + a selected destination — set via
  `senso generate update-settings --data '{"enable_content_generation":true,"publishers":["<publisher_id>"]}'`
  (cited-md publisher_id = afa1052b-8226-438c-895e-335dcf21743a). Then `senso engine publish --data <json>`.
- The Senso onboarding *skill* install (`npx @senso-ai/shipables ...`) was declined/blocked — not used;
  we drive Senso directly via the CLI, which is the on-target path for WAGE.md.

## Next planned task

Pre-flight DONE (Senso published live, Lapdog up, ClickHouse + Gemini verified). Building now:
`uv sync` then build-order #1 (core infra: run_agent + gemini/clickhouse/nimble clients + lapdog_setup),
then #2 ClickHouse schema, #3 DOL FLAG ingestion. Credentials in agent-root `.env.local` (gitignored):
ClickHouse + Gemini + Nimble + Senso all set.
