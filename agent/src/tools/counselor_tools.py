"""Tools available to the Counselor agent."""


def query_salary_distribution(company: str, role_family: str, level: str, location: str) -> dict:
    raise NotImplementedError


def query_peer_companies(company: str, role_family: str) -> list:
    raise NotImplementedError


def query_warn_context(company: str, timeframe_days: int) -> list:
    raise NotImplementedError


def fetch_filing_details(case_number: str) -> dict:
    raise NotImplementedError


def query_role_distribution_broadened(
    company: str, role_family: str, level_range: str, location_state: str
) -> dict:
    """Broaden the query for thin samples (adjacent levels, statewide)."""
    raise NotImplementedError


def generate_report(structured_findings: dict) -> str:
    """Return the final markdown negotiation report."""
    raise NotImplementedError


def done(report: str) -> None:
    raise NotImplementedError
