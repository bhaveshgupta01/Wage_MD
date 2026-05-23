"""FastAPI server exposing the three agents + read endpoints for the frontend.

Next.js server components read company distributions / the published index here, and the
/negotiate page calls the Counselor agent. Agent runs are synchronous (FastAPI runs sync
endpoints in a threadpool) and return the Lapdog-style trace so the UI can show the agent's
decisions.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ..agents import counselor, investigator, scout
from ..core.clickhouse_client import query
from ..normalization.companies import TARGET_COMPANIES

app = FastAPI(title="WAGE.md API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

_SLUG_TO_NAME = {c.lower().replace(" ", "-"): c for c in TARGET_COMPANIES}


class Offer(BaseModel):
    company: str
    role_family: str
    level: str = ""
    location: str = ""
    base: float = 0
    yoe: int = 0


class AnomalyIn(BaseModel):
    company: str
    severity: str = "high"
    description: str = ""


def _slug_to_company(slug: str) -> str:
    s = slug.strip().lower()
    if s in _SLUG_TO_NAME:
        return _SLUG_TO_NAME[s]
    return slug.replace("-", " ").title()


@app.get("/health")
def health() -> dict:
    n = query("SELECT count() FROM filings").result_rows[0][0]
    return {"status": "ok", "service": "wage-md", "filings": n}


@app.get("/companies")
def companies() -> dict:
    rows = query(
        "SELECT employer_normalized, count() FROM filings WHERE employer_normalized IN %(t)s "
        "GROUP BY employer_normalized ORDER BY 2 DESC", {"t": TARGET_COMPANIES},
    ).result_rows
    return {"companies": [{"name": r[0], "slug": r[0].lower().replace(" ", "-"), "filings": r[1]} for r in rows]}


@app.get("/company/{slug}")
def get_company(slug: str) -> dict:
    company = _slug_to_company(slug)
    rows = query(
        "SELECT role_family, level_normalized, count(), round(quantile(0.5)(wage_low_usd)), "
        "round(quantile(0.75)(wage_low_usd)), round(quantile(0.9)(wage_low_usd)) "
        "FROM filings WHERE employer_normalized=%(c)s AND level_normalized!='Unknown' AND wage_low_usd>0 "
        "GROUP BY role_family, level_normalized HAVING count()>=2 ORDER BY 4 DESC LIMIT 40",
        {"c": company},
    ).result_rows
    total = query(
        "SELECT count() FROM filings WHERE employer_normalized=%(c)s AND wage_low_usd>0", {"c": company}
    ).result_rows[0][0]
    pub = query(
        "SELECT page_url, toString(last_published) FROM published_pages FINAL "
        "WHERE employer_normalized=%(c)s ORDER BY version DESC LIMIT 1", {"c": company}
    ).result_rows
    return {
        "company": company,
        "total_filings": total,
        "rows": [
            {"role_family": r[0], "level": r[1], "sample_size": r[2],
             "p50": int(r[3]), "p75": int(r[4]), "p90": int(r[5])}
            for r in rows
        ],
        "citedUrl": pub[0][0] if pub else None,
    }


@app.post("/negotiate")
def negotiate(offer: Offer) -> dict:
    return counselor.run(offer.model_dump())


@app.post("/scout/run")
def run_scout() -> dict:
    return scout.run()


@app.post("/investigate")
def run_investigator(anomaly: AnomalyIn) -> dict:
    return investigator.run(anomaly.model_dump())


@app.get("/index")
def list_published() -> dict:
    rows = query(
        "SELECT employer_normalized, page_url, toString(last_published), sample_size "
        "FROM published_pages FINAL ORDER BY last_published DESC"
    ).result_rows
    return {"pages": [{"company": r[0], "url": r[1], "last_published": r[2], "sample_size": r[3]} for r in rows]}
