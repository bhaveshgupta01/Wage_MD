# WAGE.md

**The salary index built from federal filings — agent-discoverable, every number cited.**

> 🏆 **2nd place — Nimble track**, Agentic Engineering Hackathon (Datadog NYC).

Glassdoor is rumor. Levels.fyi is crowdsourced. But the US Department of Labor has
the *real* numbers: every company sponsoring an H1B or PERM case must legally disclose
actual salaries by job title. WAGE.md ingests those ~2.5M disclosures, normalizes them
across companies and role taxonomies, autonomously investigates anomalies, and publishes
a public, citable salary index to [cited.md](https://cited.md).

![WAGE.md — the intro page](docs/screenshots/wage-md-home.png)

> Built solo in 8 hours for the Agentic Engineering Hackathon at Datadog NYC.

## This is agentic, not a pipeline

WAGE.md is **three autonomous agents**, each running an observe → decide → act loop via
Gemini function calling (shared `run_agent()` core, `max_iterations=5`):

| Agent | Goal | Decides |
|---|---|---|
| **Scout** | Keep the corpus fresh | Which source to poll next (staleness × change-probability × rate budget) |
| **Investigator** | Handle anomalies | Whether a data shift / WARN filing / new company warrants republishing |
| **Counselor** | Negotiation reports | What evidence to gather until confident, then ship a cited report |

Every tool call is wrapped in a Lapdog span — the trace tree is the visible proof of agency.

## Tech stack

- **Backend:** Python 3.11+ · FastAPI · Gemini 2.5 (Pro for normalization, Flash for loops/reports)
- **Store:** ClickHouse Cloud (free tier) — sub-100ms percentile queries over millions of filings
- **Scraping:** Nimble
- **Publishing:** Senso → cited.md (GitHub Pages fallback)
- **Observability:** Lapdog (Datadog LLM tracing)
- **Frontend:** Next.js 14 App Router + Tailwind

## Quick start

```bash
cp .env.example .env.local   # fill in keys
make setup                   # install agent + frontend deps
make demo                    # boot everything for the demo
```

See [SPEC.md](SPEC.md) for the full technical specification, [CLAUDE.md](CLAUDE.md) for
living project context, and [DECISIONS.md](DECISIONS.md) for the architecture rationale.

## Make targets

| Command | Does |
|---|---|
| `make setup` | Install Python (uv) + Node deps, scaffold env |
| `make ingest` | Run the Scout agent once |
| `make normalize` | Run the title/level normalization batch |
| `make publish` | Run the Investigator to regenerate + publish briefs |
| `make api` | Start the FastAPI server |
| `make frontend` | Start the Next.js dev server |
| `make demo` | Boot everything for video recording |
| `make test-senso` | Pre-flight: Senso publish + retrieve check |
| `make test-lapdog` | Pre-flight: verify Lapdog dashboard wiring |

Built with **Nimble · ClickHouse · Senso · Lapdog · Gemini**.
