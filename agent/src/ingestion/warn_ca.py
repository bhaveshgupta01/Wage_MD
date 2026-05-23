"""California WARN Act ingestion (priority state).

Source: https://edd.ca.gov/jobs_and_training/Layoff_Services_WARN.htm — fetched via Nimble.
Maps to the `warn_filings` schema (employer, state, notice_date, effective_date,
employees_affected, raw_data).

TODO(ingestion): implement fetch() + parse().
"""
