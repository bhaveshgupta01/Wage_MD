"""DOL FLAG quarterly disclosure ingestion.

Downloads PERM_Disclosure_Data_FY{year}_Q{q}.csv and LCA_Disclosure_Data_FY{year}_Q{q}.xlsx
from https://flag.dol.gov/case-data (last ~4 quarters), parses with pandas, maps key fields
(EMPLOYER_NAME, JOB_TITLE, SOC_CODE/TITLE, WAGE_RATE_OF_PAY_FROM/TO, WAGE_UNIT_OF_PAY,
WORKSITE_CITY/STATE, CASE_NUMBER, DECISION_DATE) to the `filings` schema, ingests to ClickHouse.

TODO(ingestion): implement download(), parse(), and to_filings().
"""
