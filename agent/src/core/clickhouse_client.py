"""ClickHouse Cloud client + schema management.

Connects via clickhouse-connect (HTTPS, secure). Wraps queries in a `clickhouse.query`
Lapdog span (query_kind, rows_returned, latency_ms). Owns the schema DDL from SPEC.md
(filings, salary_distributions MV, warn_filings, company_levels, published_pages, anomalies).

TODO(core): implement get_client(), apply_schema(), and typed query helpers.
"""
import argparse


def apply_schema() -> None:
    """Create all tables + the materialized view (idempotent)."""
    raise NotImplementedError("schema DDL not implemented in skeleton")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ClickHouse schema management")
    parser.add_argument("--apply-schema", action="store_true", help="Create tables + MV")
    args = parser.parse_args()
    if args.apply_schema:
        apply_schema()
    else:
        parser.print_help()
