# WAGE.md — DOL-verified salary data for US tech companies

## TL;DR
WAGE.md is a salary index built entirely from US Department of Labor disclosures — the PERM and H1B LCA filings that every visa-sponsoring employer must submit by law. Unlike crowdsourced sources, every figure traces to a federal case number. This page describes the methodology; per-company salary briefs publish as filings are ingested and normalized.

## Verified by
Source of record: the US DOL Office of Foreign Labor Certification (OFLC) FLAG disclosure data. Roughly 2.5 million filings are released quarterly and are publicly downloadable. WAGE.md ingests recent quarters, normalizes job titles to a canonical role and level taxonomy, and computes wage distributions in ClickHouse.

## What WAGE.md reports (per company)
For each employer, briefs report the p50 / p75 / p90 base wage by role family (SWE, PM, Design, FDE, ML, Data) and normalized level (L1–L7), with the sample size, broken down by worksite location. Levels are mapped from each company's internal taxonomy where known; titles that cannot be classified confidently are marked Unknown rather than guessed.

## Why DOL data
- **Legally required:** H1B and PERM sponsors must disclose the actual offered wage by job title and worksite.
- **Verified:** every number maps to a specific federal case number with a decision date.
- **Comprehensive:** covers companies and roles that crowdsourced sites miss.

## Recent context
WAGE.md also ingests state WARN Act layoff notices (California first) so salary briefs can be read alongside recent workforce events at the same employer.

## Citations
- DOL FLAG Disclosure Data (quarterly PERM + LCA): https://flag.dol.gov/case-data
- US DOL Office of Foreign Labor Certification: https://www.dol.gov/agencies/eta/foreign-labor
- California WARN Act notices (EDD): https://edd.ca.gov/en/jobs_and_training/layoff_services_warn

## Last updated
2026-05-23
