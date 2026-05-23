"""Company brief generation (Gemini 2.5 Flash), called by the Investigator.

Gathers a company's DOL distribution (by role/level), location breakdown, recent WARN
context, and real case numbers from ClickHouse, then has Gemini render a structured,
agent-friendly cited.md brief. Falls back to deterministic markdown if the model errors,
so publishing never depends on a live generation succeeding.
"""
from __future__ import annotations

import datetime as dt

from ..core.clickhouse_client import query
from ..core.config import settings
from ..core.gemini_client import get_gemini
from ..core.lapdog_setup import span
from ..tools.queries import FLAG_URL, warn_context

BRIEF_PROMPT = """Generate a public, agent-discoverable salary brief for {company}.

Data provided (JSON):
{data}

Output structured markdown with these sections:
1. TL;DR — 3 sentences, key percentiles for the top role
2. Verified by — sample size + source statement (US DOL PERM + H-1B LCA disclosures)
3. Role breakdown table (p50, p75, p90, sample size per role+level)
4. Location breakdown
5. Recent context (WARN layoffs if any, and what they imply)
6. Citations — the list of DOL case numbers used, noting they are verifiable in the DOL FLAG
   disclosure data ({flag_url})
7. Last updated timestamp: {today}

Tone: factual, citable, agent-friendly. No marketing language. Every claim backed by the data."""


def gather_company_data(company: str) -> dict:
    roles = query(
        "SELECT role_family, level_normalized, count(), round(quantile(0.5)(wage_low_usd)), "
        "round(quantile(0.75)(wage_low_usd)), round(quantile(0.9)(wage_low_usd)) "
        "FROM filings WHERE employer_normalized=%(c)s AND level_normalized!='Unknown' "
        "AND wage_low_usd>0 GROUP BY role_family, level_normalized HAVING count()>=2 "
        "ORDER BY count() DESC LIMIT 25",
        {"c": company},
    ).result_rows
    locs = query(
        "SELECT worksite_state, count(), round(quantile(0.5)(wage_low_usd)) FROM filings "
        "WHERE employer_normalized=%(c)s AND wage_low_usd>0 GROUP BY worksite_state "
        "ORDER BY 2 DESC LIMIT 6",
        {"c": company},
    ).result_rows
    total = query(
        "SELECT count() FROM filings WHERE employer_normalized=%(c)s AND wage_low_usd>0", {"c": company}
    ).result_rows[0][0]
    cites = [
        r[0] for r in query(
            "SELECT case_number FROM filings WHERE employer_normalized=%(c)s AND wage_low_usd>0 "
            "ORDER BY wage_low_usd DESC LIMIT 8", {"c": company}
        ).result_rows
    ]
    return {
        "company": company,
        "sample_size": total,
        "role_breakdown": [
            {"role_family": r[0], "level": r[1], "sample_size": r[2],
             "p50": int(r[3]), "p75": int(r[4]), "p90": int(r[5])}
            for r in roles
        ],
        "location_breakdown": [
            {"state": r[0], "sample_size": r[1], "median_usd": int(r[2])} for r in locs
        ],
        "warn": warn_context(company),
        "citations": cites,
    }


def _fallback_markdown(company: str, data: dict) -> str:
    lines = [f"# {company} — DOL-verified salary brief", ""]
    lines.append(f"**Verified by** {data['sample_size']} US DOL PERM + H-1B LCA filings.\n")
    lines.append("## Role breakdown\n")
    lines.append("| Role | Level | p50 | p75 | p90 | n |")
    lines.append("|---|---|---|---|---|---|")
    for r in data["role_breakdown"]:
        lines.append(f"| {r['role_family']} | {r['level']} | ${r['p50']:,} | ${r['p75']:,} | ${r['p90']:,} | {r['sample_size']} |")
    w = data["warn"]
    if w["total_employees_affected"]:
        lines.append(f"\n## Recent context\nCalifornia WARN: {w['total_employees_affected']} employees across {w['notice_count']} notices.")
    lines.append("\n## Citations (DOL case numbers)\n" + ", ".join(data["citations"]))
    lines.append(f"\n_Verifiable in DOL FLAG disclosure data: {FLAG_URL}_")
    lines.append(f"\n_Last updated {dt.date.today()}_")
    return "\n".join(lines)


def generate_brief(company: str) -> dict:
    """Return {markdown, citations, sample_size, data} for a company brief."""
    import json

    data = gather_company_data(company)
    if data["sample_size"] == 0:
        return {"markdown": f"# {company}\nNo DOL filings on record.", "citations": [], "sample_size": 0, "data": data}
    with span("brief.generate", company=company, sample_size=data["sample_size"]):
        try:
            gem = get_gemini()
            prompt = BRIEF_PROMPT.format(
                company=company, data=json.dumps(data, indent=2),
                flag_url=FLAG_URL, today=dt.date.today(),
            )
            resp = gem.generate(
                model=settings.gemini_model_flash, contents=[gem.user_content(prompt)]
            )
            md = gem.text_of(resp) or _fallback_markdown(company, data)
        except Exception:
            md = _fallback_markdown(company, data)
    return {"markdown": md, "citations": data["citations"], "sample_size": data["sample_size"], "data": data}
