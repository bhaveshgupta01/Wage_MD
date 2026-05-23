"""Nimble scraping client.

Fetches from sources designed to resist scraping (state WARN portals, career pages) via
Nimble's Web API. Wrapped in a `nimble.fetch` Lapdog span (source, status_code, bytes).
DOL FLAG files are plain public downloads and use httpx directly (see ingestion/dol_flag.py),
not Nimble.

NOTE: exact Web API response field names are confirmed against the live API when WARN
ingestion is built; `html_of()` checks the common candidates defensively.
"""
from __future__ import annotations

from typing import Any

import httpx

from .config import settings
from .lapdog_setup import span

NIMBLE_WEB_API = "https://api.webit.live/api/v1/realtime/web"


class NimbleClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.nimble_api_key

    def fetch_url(
        self,
        url: str,
        *,
        render: bool = False,
        country: str = "US",
        method: str = "GET",
        timeout: float = 90.0,
    ) -> dict[str, Any]:
        """Fetch a URL through Nimble. Returns the parsed JSON response."""
        with span("nimble.fetch", source=url, render=render) as s:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "url": url,
                "method": method,
                "country": country,
                "render": render,
                "format": "json",
            }
            r = httpx.post(NIMBLE_WEB_API, headers=headers, json=payload, timeout=timeout)
            s.set_tag("status_code", r.status_code)
            s.set_tag("bytes", len(r.content))
            r.raise_for_status()
            return r.json()

    @staticmethod
    def html_of(resp: dict[str, Any]) -> str:
        for key in ("html_content", "content", "html", "body", "page"):
            v = resp.get(key)
            if isinstance(v, str) and v:
                return v
        # sometimes nested under "data"/"parsing"
        for key in ("data", "parsing", "result"):
            sub = resp.get(key)
            if isinstance(sub, dict):
                inner = NimbleClient.html_of(sub)
                if inner:
                    return inner
        return ""


_client: NimbleClient | None = None


def get_nimble() -> NimbleClient:
    global _client
    if _client is None:
        _client = NimbleClient()
    return _client


def preflight(url: str = "https://example.com") -> None:
    try:
        resp = get_nimble().fetch_url(url)
        html = NimbleClient.html_of(resp)
        print(f"Nimble OK — fetched {url}, top-level keys: {list(resp)[:8]}, html chars: {len(html)}")
    except Exception as e:  # pragma: no cover
        print(f"Nimble fetch failed: {type(e).__name__}: {e}")


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="Nimble fetch pre-flight")
    p.add_argument("--preflight", action="store_true")
    p.add_argument("--url", default="https://example.com")
    a = p.parse_args()
    preflight(a.url) if a.preflight else p.print_help()
