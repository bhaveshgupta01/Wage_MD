"""FastAPI server exposing the three agents + read endpoints for the frontend.

Server components in the Next.js app query ClickHouse through this middleware, and the
/negotiate page calls the Counselor agent here. Routes are stubbed for the skeleton.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="WAGE.md API", version="0.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo only; tighten if needed
    allow_methods=["*"],
    allow_headers=["*"],
)


class Offer(BaseModel):
    company: str
    role_family: str
    level: str
    location: str
    base: float
    yoe: int


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "wage-md"}


@app.get("/company/{slug}")
def get_company(slug: str) -> dict:
    """Percentile distribution + published cited.md link for a company.

    TODO(api): query ClickHouse (salary_distributions MV + published_pages).
    """
    raise NotImplementedError


@app.post("/negotiate")
def negotiate(offer: Offer) -> dict:
    """Run the Counselor agent on an offer and return the cited report.

    TODO(api): call agents.counselor.run(offer.model_dump()).
    """
    raise NotImplementedError


@app.get("/index")
def list_published() -> dict:
    """List all published cited.md pages.

    TODO(api): query published_pages.
    """
    raise NotImplementedError
