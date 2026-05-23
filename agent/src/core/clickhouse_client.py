"""ClickHouse Cloud client + schema management.

Connects via clickhouse-connect (HTTPS). Queries/inserts are wrapped in a `clickhouse.query`
Lapdog span (kind, rows, latency_ms). Owns the SPEC.md schema DDL: filings, the
salary_distributions AggregatingMergeTree materialized view (percentile lookups via
quantileState), warn_filings, company_levels, published_pages, anomalies.
"""
from __future__ import annotations

import time
from typing import Any, Sequence

import clickhouse_connect
from clickhouse_connect.driver.client import Client

from .config import settings
from .lapdog_setup import span

# Order matters: `filings` must exist before its materialized view.
SCHEMA: list[str] = [
    """
    CREATE TABLE IF NOT EXISTS filings (
        case_number String,
        case_type Enum('PERM' = 1, 'LCA' = 2),
        decision_date Date,
        employer_name_raw String,
        employer_normalized String,
        job_title_raw String,
        soc_code String,
        soc_title String,
        role_family Enum('SWE' = 1, 'PM' = 2, 'Design' = 3, 'FDE' = 4,
                         'ML' = 5, 'Data' = 6, 'Other' = 7),
        level_normalized Enum('L1' = 1, 'L2' = 2, 'L3' = 3, 'L4' = 4,
                              'L5' = 5, 'L6' = 6, 'L7' = 7, 'Unknown' = 99),
        normalization_confidence Float32,
        wage_low_usd Float64,
        wage_high_usd Float64,
        wage_unit String,
        worksite_city String,
        worksite_state String,
        ingested_at DateTime DEFAULT now()
    ) ENGINE = MergeTree()
    PARTITION BY toYYYYMM(decision_date)
    ORDER BY (employer_normalized, role_family, level_normalized, decision_date)
    """,
    """
    CREATE MATERIALIZED VIEW IF NOT EXISTS salary_distributions
    ENGINE = AggregatingMergeTree()
    PARTITION BY year
    ORDER BY (employer_normalized, role_family, level_normalized, worksite_state, year)
    AS SELECT
        employer_normalized,
        role_family,
        level_normalized,
        worksite_state,
        toYear(decision_date) AS year,
        quantileState(0.5)(wage_low_usd) AS p50,
        quantileState(0.75)(wage_low_usd) AS p75,
        quantileState(0.9)(wage_low_usd) AS p90,
        count() AS sample_size
    FROM filings
    WHERE level_normalized != 'Unknown'
    GROUP BY employer_normalized, role_family, level_normalized, worksite_state, year
    """,
    """
    CREATE TABLE IF NOT EXISTS warn_filings (
        filing_id String,
        employer_normalized String,
        state String,
        notice_date Date,
        effective_date Date,
        employees_affected UInt32,
        raw_data String,
        ingested_at DateTime DEFAULT now()
    ) ENGINE = MergeTree()
    ORDER BY (employer_normalized, notice_date)
    """,
    """
    CREATE TABLE IF NOT EXISTS company_levels (
        employer_normalized String,
        internal_level String,
        canonical_level Enum('L1' = 1, 'L2' = 2, 'L3' = 3, 'L4' = 4,
                             'L5' = 5, 'L6' = 6, 'L7' = 7),
        role_family String,
        source_url String,
        notes String
    ) ENGINE = MergeTree()
    ORDER BY (employer_normalized, internal_level)
    """,
    """
    CREATE TABLE IF NOT EXISTS published_pages (
        employer_normalized String,
        page_url String,
        last_published DateTime,
        sample_size UInt32,
        version UInt32
    ) ENGINE = ReplacingMergeTree(version)
    ORDER BY (employer_normalized)
    """,
    """
    CREATE TABLE IF NOT EXISTS anomalies (
        anomaly_id String,
        detected_at DateTime,
        severity Enum('low' = 1, 'medium' = 2, 'high' = 3),
        description String,
        company String,
        investigation_status Enum('open' = 1, 'investigating' = 2,
                                  'resolved' = 3, 'dismissed' = 4),
        investigation_notes String
    ) ENGINE = MergeTree()
    ORDER BY (detected_at, severity)
    """,
]

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = clickhouse_connect.get_client(
            host=settings.clickhouse_host,
            port=settings.clickhouse_port,
            username=settings.clickhouse_user,
            password=settings.clickhouse_password,
            secure=settings.clickhouse_secure,
            database=settings.clickhouse_database,
        )
    return _client


def query(sql: str, parameters: dict | None = None, kind: str = "select") -> Any:
    with span("clickhouse.query", kind=kind) as s:
        t0 = time.time()
        res = get_client().query(sql, parameters=parameters or {})
        s.set_tag("rows", len(res.result_rows))
        s.set_tag("latency_ms", round((time.time() - t0) * 1000, 1))
        return res


def query_dicts(sql: str, parameters: dict | None = None) -> list[dict]:
    res = query(sql, parameters)
    cols = res.column_names
    return [dict(zip(cols, row)) for row in res.result_rows]


def command(sql: str, parameters: dict | None = None) -> None:
    with span("clickhouse.query", kind="command"):
        get_client().command(sql, parameters=parameters or {})


def insert(table: str, data: Sequence[Sequence[Any]], column_names: list[str]) -> int:
    with span("clickhouse.query", kind="insert", table=table) as s:
        t0 = time.time()
        get_client().insert(table, data, column_names=column_names)
        s.set_tag("rows", len(data))
        s.set_tag("latency_ms", round((time.time() - t0) * 1000, 1))
        return len(data)


def apply_schema() -> None:
    """Create all tables + the materialized view (idempotent)."""
    client = get_client()
    for i, ddl in enumerate(SCHEMA, 1):
        with span("clickhouse.query", kind="ddl", stmt=i):
            client.command(ddl)
    print(f"Applied {len(SCHEMA)} schema statements to ClickHouse db='{settings.clickhouse_database}'.")


def ping() -> bool:
    try:
        res = get_client().query("SELECT 1")
        return res.result_rows[0][0] == 1
    except Exception as e:  # pragma: no cover
        print(f"ClickHouse ping failed: {e}")
        return False


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="ClickHouse schema management")
    p.add_argument("--apply-schema", action="store_true", help="Create tables + MV")
    p.add_argument("--ping", action="store_true", help="SELECT 1 connectivity check")
    p.add_argument("--tables", action="store_true", help="List tables")
    a = p.parse_args()
    if a.ping:
        print("ping ok" if ping() else "ping FAILED")
    elif a.apply_schema:
        apply_schema()
    elif a.tables:
        for r in query("SHOW TABLES").result_rows:
            print(r[0])
    else:
        p.print_help()
