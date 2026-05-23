# PROGRESS.md — append-only log

Each entry: timestamp · what completed · what's next.

---

### 2026-05-23 13:09 EDT
**Done:** Skeleton complete — full directory tree per SPEC.md "Project structure" with
README.md stubs; root files (README, CLAUDE, PROGRESS, DECISIONS, Makefile, .env.example,
.gitignore, docker-compose.yml); Python agent project scaffold (pyproject.toml + stub
modules across core/agents/tools/ingestion/normalization/publishing/api); Next.js 14 +
Tailwind frontend scaffold (/, /company/[slug], /negotiate, /about, /index stubs); canonical
SPEC.md extracted into project root; git initialized and committed as v0.0-skeleton.
**Next:** Beginning pre-flight checks (Senso publish test, Lapdog install/verify, ClickHouse
Cloud provisioning, Gemini + Nimble credential checks). Awaiting user go-ahead before feature code.

---

### 2026-05-23 13:35 EDT
**Done (pre-flight):**
- ClickHouse Cloud ✅ — `SELECT 1` returns; server 25.12.1.1497. Creds in `.env.local`.
- Gemini ✅ — API key provisioned via gcloud in project `nyu-clopud-hw2`; models list reachable
  (gemini-2.5-pro + gemini-2.5-flash present). Key in `.env.local`.
- Nimble — API key stored in `.env.local` (live fetch test still pending).
- Senso — API key stored; `@senso-ai/cli@0.11.0` installed; `senso whoami`/`org get` OK.
  Org = **LibralPanda** (slug libralpanda, free tier, site libralpanda.vercel.app), created today,
  `content_auto_publish:false`, `enable_content_generation:false`.
- Senso onboarding skill (`npx @senso-ai/shipables install senso-ai/senso-onboarding`) **BLOCKED**
  by Claude Code auto-mode safety classifier — not worked around. Decision deferred to user
  (the full auto-publish onboarding is also off-target for WAGE.md's salary-brief pipeline; see DECISIONS D6).
**Next:** Resolve Senso path (run onboarding manually + restart session, OR do the SPEC-aligned
Senso REST publish pre-flight). Then Lapdog install + Nimble fetch test. Awaiting go-ahead for
build-order #1 (core infra).
