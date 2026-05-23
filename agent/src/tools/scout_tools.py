"""Tools available to the Scout agent (Gemini function-calling schemas + impls)."""


def check_source_freshness(source: str) -> dict:
    """Return last_polled, expected_change_rate, rate_limit_remaining for a source."""
    raise NotImplementedError


def fetch_source(source: str, since_date: str) -> dict:
    """Pull new filings from a source via Nimble."""
    raise NotImplementedError


def validate_filings(filings: list) -> dict:
    """Sanity-check filings; return issues found."""
    raise NotImplementedError


def commit_to_clickhouse(filings: list) -> int:
    """Insert filings; return row count."""
    raise NotImplementedError


def flag_anomaly(description: str, severity: str) -> None:
    """Hand an anomaly to the Investigator."""
    raise NotImplementedError


def done() -> None:
    """Exit the Scout loop."""
    raise NotImplementedError
