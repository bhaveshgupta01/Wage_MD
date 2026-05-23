"""Batch-publish company briefs to cited.md — fills the public WAGE.md index.

Generates each target company's brief from current DOL+WARN data and publishes it to cited.md
via Senso, recording the URL in published_pages. Companies below min_sample are skipped (we
don't publish briefs we can't stand behind).
"""
from __future__ import annotations

import argparse

from ..core.lapdog_setup import flush, span
from ..normalization.companies import TARGET_COMPANIES
from . import brief_generator, senso_client


def publish_briefs(companies: list[str] | None = None, min_sample: int = 10) -> list[dict]:
    if companies is None:  # default: every company in the corpus with enough filings
        from ..core.clickhouse_client import query

        companies = [
            r[0] for r in query(
                "SELECT employer_normalized, count() c FROM filings WHERE wage_low_usd>0 "
                "GROUP BY employer_normalized HAVING c >= %(m)s ORDER BY c DESC", {"m": min_sample},
            ).result_rows
        ] or TARGET_COMPANIES
    results: list[dict] = []
    with span("publish.briefs", companies=len(companies)):
        for c in companies:
            brief = brief_generator.generate_brief(c)
            if brief["sample_size"] < min_sample:
                results.append({"company": c, "skipped": True, "sample_size": brief["sample_size"]})
                print(f"  skip {c}: only {brief['sample_size']} filings")
                continue
            res = senso_client.publish_brief(
                c, brief["markdown"],
                summary=f"DOL-verified salary brief for {c} (WAGE.md).",
                sample_size=brief["sample_size"],
            )
            results.append({"company": c, **res})
            print(f"  published {c}: {res.get('url')}")
    flush()
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Publish company briefs to cited.md")
    p.add_argument("--companies", nargs="*", default=None)
    p.add_argument("--min-sample", type=int, default=10)
    a = p.parse_args()
    out = publish_briefs(a.companies, a.min_sample)
    published = [r for r in out if r.get("url")]
    print(f"\nPublished {len(published)}/{len(out)} briefs.")
