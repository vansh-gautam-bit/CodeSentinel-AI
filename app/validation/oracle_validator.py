
ALLOWED_SOURCE_TYPES = {
    "specification",
    "documentation",
    "issue",
    "changelog",
    "maintainer_confirmation",
    "existing_tests",
    "other",
}

ALLOWED_DECISIONS = {
    "pending",
    "accepted",
    "rejected",
}


def validate_oracle_record(record: dict) -> dict:
    """
    Evaluate whether an expected-behaviour record has
    sufficient provenance and human-review information.

    This does not independently prove that behaviour is correct.
    """

    required_evidence = [
        "expected_behavior",
        "source_type",
        "source_reference",
    ]

    missing_evidence = [
        field
        for field in required_evidence
        if not record.get(field)
    ]

    if missing_evidence:
        return {
            "status": "insufficient_evidence",
            "reasons": [
                f"Missing required evidence: {field}"
                for field in missing_evidence
            ],
        }

    source_type = record["source_type"]

    if source_type not in ALLOWED_SOURCE_TYPES:
        return {
            "status": "insufficient_evidence",
            "reasons": ["Unsupported source_type."],
        }

    decision = record.get("decision", "pending")

    if decision not in ALLOWED_DECISIONS:
        return {
            "status": "insufficient_evidence",
            "reasons": ["Invalid review decision."],
        }

    if decision == "pending":
        return {
            "status": "pending_human_review",
            "reasons": ["Expected behaviour requires human review."],
        }

    missing_review = [
        field
        for field in ("reviewer", "rationale")
        if not record.get(field)
    ]

    if missing_review:
        return {
            "status": "pending_human_review",
            "reasons": [
                f"Human review is incomplete: {field}"
                for field in missing_review
            ],
        }

    return {
        "status": decision,
        "reasons": [],
    }
