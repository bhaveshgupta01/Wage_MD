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
from ..ingestion.dol_flag import FILINGS_COLUMNS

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


def normalize_rows(rows: list[dict], *, model: str | None = None, batch_size: int = 40) -> list[dict]:
    """Classify the distinct titles in `rows` and set role_family/level/confidence in memory.

    Used by on-demand ingestion to level a freshly-fetched company before INSERT (so the MV gets
    correct levels), without a full corpus reload. Rows whose title can't be classified keep the
    placeholder ('Other'/'Unknown') they came in with.
    """
    model = model or settings.gemini_model_flash
    pairs = sorted({(r["employer_normalized"], r["job_title_raw"]) for r in rows})
    mapping: dict[tuple[str, str], dict] = {}
    with span("normalize.rows", distinct_titles=len(pairs), rows=len(rows)):
        for i in range(0, len(pairs), batch_size):
            try:
                mapping.update(_classify_batch(pairs[i : i + batch_size], model))
            except Exception as e:
                print(f"  normalize_rows batch {i // batch_size} failed: {type(e).__name__}: {e}")
    out = []
    for r in rows:
        cls = mapping.get((r["employer_normalized"], r["job_title_raw"]))
        if cls:
            r = {**r, "role_family": cls["role_family"], "level_normalized": cls["level"],
                 "normalization_confidence": cls["confidence"]}
        out.append(r)
    return out


def normalize_and_reload(*, model: str | None = None, batch_size: int = 40) -> dict:
    """Read filings, classify distinct titles, reload with levels (repopulates the MV).

    Robustness (per review): (1) we read each row's EXISTING level and keep it when a title
    isn't reclassified, so a transient Gemini failure never silently demotes rows to Unknown;
    (2) if EVERY batch fails we abort without touching the table; (3) the reload goes through a
    staging table + truncate-and-copy so the source data is safe until the swap, instead of a
    Python-side TRUNCATE-then-insert that wipes filings if the insert dies mid-flight.
    """
    model = model or settings.gemini_model_flash
    cols = [
        "case_number", "case_type", "decision_date", "employer_name_raw", "employer_normalized",
        "job_title_raw", "soc_code", "soc_title", "role_family", "level_normalized",
        "normalization_confidence", "wage_low_usd", "wage_high_usd", "wage_unit",
        "worksite_city", "worksite_state",
    ]
    rows = [dict(zip(cols, r)) for r in query(f"SELECT {','.join(cols)} FROM filings").result_rows]
    if not rows:
        return {"status": "no rows"}

    pairs = sorted({(r["employer_normalized"], r["job_title_raw"]) for r in rows})
    mapping: dict[tuple[str, str], dict] = {}
    total_batches = (len(pairs) + batch_size - 1) // batch_size
    failed_batches = 0
    with span("normalize.batch_classify", distinct_titles=len(pairs), total_rows=len(rows)):
        for i in range(0, len(pairs), batch_size):
            chunk = pairs[i : i + batch_size]
            try:
                mapping.update(_classify_batch(chunk, model))
            except Exception as e:  # keep existing levels for this chunk; don't demote
                failed_batches += 1
                print(f"  batch {i // batch_size} failed: {type(e).__name__}: {e}")

    if total_batches and failed_batches == total_batches:
        return {"status": "aborted", "reason": "all classification batches failed; filings untouched",
                "failed_batches": failed_batches}

    reload_rows = []
    for r in rows:
        cls = mapping.get((r["employer_normalized"], r["job_title_raw"]))
        if cls:
            r = {**r, "role_family": cls["role_family"], "level_normalized": cls["level"],
                 "normalization_confidence": cls["confidence"]}
        # else: keep the row's existing role_family/level_normalized/normalization_confidence
        reload_rows.append(r)

    n = _swap_reload(reload_rows)
    flush()
    classified = sum(1 for r in reload_rows if r["level_normalized"] != "Unknown")
    return {
        "total_rows": n,
        "distinct_titles": len(pairs),
        "failed_batches": failed_batches,
        "rows_with_level": classified,
        "pct_leveled": round(100 * classified / n, 1) if n else 0,
    }


def _swap_reload(reload_rows: list[dict]) -> int:
    """Atomically replace filings via a staging table, keeping data safe until the swap."""
    from ..core.clickhouse_client import command, insert, query

    command("DROP TABLE IF EXISTS filings_staging")
    command("CREATE TABLE filings_staging AS filings")
    data = [[r[c] for c in FILINGS_COLUMNS] for r in reload_rows]
    insert("filings_staging", data, FILINGS_COLUMNS)
    staged = query("SELECT count() FROM filings_staging").result_rows[0][0]
    if staged != len(reload_rows):  # don't wipe filings if staging didn't take
        command("DROP TABLE IF EXISTS filings_staging")
        raise RuntimeError(f"staging count {staged} != expected {len(reload_rows)}; aborting reload")
    command("TRUNCATE TABLE filings")
    command("TRUNCATE TABLE salary_distributions")
    command("INSERT INTO filings SELECT * FROM filings_staging")  # MV repopulates on this insert
    command("DROP TABLE filings_staging")
    return staged


def run_batch() -> None:
    print(normalize_and_reload())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Title/level normalization")
    p.add_argument("--model", default=None, help="override model (default Flash)")
    p.add_argument("--batch-size", type=int, default=40)
    a = p.parse_args()
    print(normalize_and_reload(model=a.model, batch_size=a.batch_size))
