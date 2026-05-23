"""Senso client — publish structured briefs to public cited.md URLs with citations preserved.

Flow: ingest brief markdown + citation metadata -> Senso publishes to a permanent cited.md
URL -> URL recorded in the `published_pages` table. Wraps publish in a `senso.publish`
Lapdog span (company, page_url, success). If the pre-flight fails, switch to
github_pages_fallback immediately (see SPEC.md).

TODO(publishing): implement publish(company, content, citations) -> url.
"""
import argparse


def preflight() -> None:
    """Minimal ingest + publish + retrieve; confirm citations preserved and URL resolves."""
    raise NotImplementedError("Senso pre-flight not implemented in skeleton")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Senso pre-flight check")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    preflight() if args.preflight else parser.print_help()
