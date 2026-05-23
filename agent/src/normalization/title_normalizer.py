"""Title + level normalization via Gemini 2.5 Pro.

Batch-classifies raw DOL job titles into the canonical taxonomy
(role_family: SWE/PM/Design/FDE/ML/Data/Other; level: L1-L7/Unknown) with a confidence
score, using the normalization system prompt + company-specific level knowledge in SPEC.md.
Never guesses: returns Unknown with confidence < 0.5 when unsure. Results cached for the
demo's top companies. Writes level_normalized / role_family / normalization_confidence back
to ClickHouse.

TODO(normalization): implement normalize_title() and run_batch().
"""


def run_batch() -> None:
    """Normalize unprocessed filings in ClickHouse."""
    raise NotImplementedError("normalization not implemented in skeleton")


if __name__ == "__main__":
    run_batch()
