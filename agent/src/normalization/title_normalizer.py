"""Title + level normalization via Gemini.

Batch-classifies raw DOL job titles into the canonical taxonomy (role_family:
SWE/PM/Design/FDE/ML/Data/Other; level: L1-L7/Unknown) with a confidence score, using the
SPEC.md system prompt + company-specific level knowledge. Never guesses: returns Unknown
with confidence < 0.5 when unsure.

ClickHouse MergeTree is append-only and the salary_distributions MV only triggers on INSERT,
so we read filings back, classify the DISTINCT (employer, title) pairs (dedup keeps Gemini
calls small), then TRUNCATE + reload with levels filled — which repopulates the MV correctly.
Uses Flash for speed in the hackathon window (these tech titles classify cleanly); set
--model gemini-2.5-pro for the SPEC-default higher-accuracy pass.
"""
from __future__ import annotations

import argparse
import json

from ..core.clickhouse_client import query
from ..core.config import settings
from ..core.gemini_client import get_gemini
from ..core.lapdog_setup import flush, span
from ..ingestion.dol_flag import FILINGS_COLUMNS, insert_filings, reset_filings

ROLE_FAMILIES = {"SWE", "PM", "Design", "FDE", "ML", "Data", "Other"}
LEVELS = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "Unknown"}

SYSTEM_PROMPT = """You normalize US Department of Labor job filing titles to a canonical taxonomy.

Taxonomy:
- role_family: SWE, PM, Design, FDE, ML, Data, Other
  * SWE = Software Engineer (frontend, backend, full-stack, infra, platform)
  * PM = Product Manager
  * Design = Product Designer, UX, UI
  * FDE = Forward Deployed Engineer, Solutions Engineer, Customer Engineer
  * ML = Machine Learning Engineer, ML Scientist, Research Engineer
  * Data = Data Scientist, Data Engineer, Analytics Engineer
  * Other = everything else

- level: L1-L7 (and Unknown)
  * L1-L2 = Junior/Entry (1-2 YOE expected)
  * L3 = Mid IC (3-5 YOE)
  * L4 = Senior IC (5-8 YOE)
  * L5 = Staff IC or first-level manager (8-12 YOE)
  * L6 = Senior Staff / Senior Manager
  * L7 = Principal / Director and above

Company-specific knowledge:
- Anthropic "Member of Technical Staff" (no suffix) ~ L5-L6 equivalent
- OpenAI "Member of Technical Staff" ~ L5
- Google: Software Engineer II=L3, III=L4, Senior=L5, Staff=L6, Senior Staff=L7
- Meta: E3=L3, E4=L4, E5=L5 (Senior), E6=L6 (Staff), E7=L7 (Principal)
- Stripe: L1=L2, L2=L3, L3=L4, L4=L5 (Staff), L5=L6
- Amazon: SDE I=L3, SDE II=L4, SDE III=L5 (Senior), Principal=L6

If you cannot confidently determine the level, return "Unknown" with confidence < 0.5.
Never guess."""

BATCH_PROMPT = """Classify each of the following {n} job filings into the taxonomy.
Each line is: <index>. employer="..." title="...".

Return ONLY a JSON array of exactly {n} objects, in the same order, each:
{{"idx": <int>, "role_family": "...", "level": "...", "confidence": 0.0-1.0}}

Filings:
{items}"""


def _classify_batch(pairs: list[tuple[str, str]], model: str) -> dict[tuple[str, str], dict]:
    gem = get_gemini()
    items = "\n".join(f'{i}. employer="{e}" title="{t}"' for i, (e, t) in enumerate(pairs))
    prompt = BATCH_PROMPT.format(n=len(pairs), items=items)
    resp = gem.generate(
        model=model,
        contents=[gem.user_content(prompt)],
        system_instruction=SYSTEM_PROMPT,
        response_json=True,
    )
    raw = gem.text_of(resp)
    start, end = raw.find("["), raw.rfind("]")
    arr = json.loads(raw[start : end + 1]) if start != -1 else []
    out: dict[tuple[str, str], dict] = {}
    for obj in arr:
        i = obj.get("idx")
        if not isinstance(i, int) or i >= len(pairs):
            continue
        rf = obj.get("role_family") if obj.get("role_family") in ROLE_FAMILIES else "Other"
        lv = obj.get("level") if obj.get("level") in LEVELS else "Unknown"
        try:
            conf = float(obj.get("confidence", 0.0))
        except (TypeError, ValueError):
            conf = 0.0
        out[pairs[i]] = {"role_family": rf, "level": lv, "confidence": round(conf, 3)}
    return out


def normalize_and_reload(*, model: str | None = None, batch_size: int = 40) -> dict:
    """Read filings, classify distinct titles, reload with levels (repopulates the MV)."""
    model = model or settings.gemini_model_flash
    cols = [
        "case_number", "case_type", "decision_date", "employer_name_raw", "employer_normalized",
        "job_title_raw", "soc_code", "soc_title", "wage_low_usd", "wage_high_usd", "wage_unit",
        "worksite_city", "worksite_state",
    ]
    rows = [dict(zip(cols, r)) for r in query(f"SELECT {','.join(cols)} FROM filings").result_rows]
    if not rows:
        return {"status": "no rows"}

    pairs = sorted({(r["employer_normalized"], r["job_title_raw"]) for r in rows})
    mapping: dict[tuple[str, str], dict] = {}
    with span("normalize.batch_classify", distinct_titles=len(pairs), total_rows=len(rows)):
        for i in range(0, len(pairs), batch_size):
            chunk = pairs[i : i + batch_size]
            try:
                mapping.update(_classify_batch(chunk, model))
            except Exception as e:  # keep going; unclassified -> Unknown
                print(f"  batch {i // batch_size} failed: {type(e).__name__}: {e}")

    reload_rows = []
    for r in rows:
        cls = mapping.get((r["employer_normalized"], r["job_title_raw"]),
                          {"role_family": "Other", "level": "Unknown", "confidence": 0.0})
        reload_rows.append({
            **r,
            "role_family": cls["role_family"],
            "level_normalized": cls["level"],
            "normalization_confidence": cls["confidence"],
        })

    reset_filings()
    n = insert_filings(reload_rows)
    flush()
    classified = sum(1 for r in reload_rows if r["level_normalized"] != "Unknown")
    return {
        "total_rows": n,
        "distinct_titles": len(pairs),
        "rows_with_level": classified,
        "pct_leveled": round(100 * classified / n, 1) if n else 0,
    }


def run_batch() -> None:
    print(normalize_and_reload())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Title/level normalization")
    p.add_argument("--model", default=None, help="override model (default Flash)")
    p.add_argument("--batch-size", type=int, default=40)
    a = p.parse_args()
    print(normalize_and_reload(model=a.model, batch_size=a.batch_size))
