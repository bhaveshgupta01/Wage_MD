"""Tools available to the Investigator agent."""


def query_salary_distribution(company: str, role_family: str, level: str, location: str) -> dict:
    raise NotImplementedError


def query_warn_filings(company: str, since_date: str) -> list:
    raise NotImplementedError


def compute_distribution_shift(company: str, role: str, level: str, window_days: int) -> dict:
    raise NotImplementedError


def fetch_filing_details(case_number: str) -> dict:
    raise NotImplementedError


def regenerate_company_brief(company: str) -> str:
    """Return regenerated markdown brief content."""
    raise NotImplementedError


def publish_to_senso(company: str, content: str, citations: list) -> str:
    """Publish to cited.md; return the page URL."""
    raise NotImplementedError


def publish_anomaly_note(title: str, body: str, citations: list) -> str:
    raise NotImplementedError


def done(summary: str) -> None:
    raise NotImplementedError
