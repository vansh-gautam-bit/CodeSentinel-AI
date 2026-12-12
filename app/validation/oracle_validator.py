
from datetime import datetime

ALLOWED_SOURCE_TYPES = {
    "specification",
    "documentation",
    "issue",
    "changelog",
    "maintainer_confirmation",
    "existing_tests",
    "other",
}

# These sources can provide evidence independent of the test itself.
INDEPENDENT_SOURCE_TYPES = {
    "specification",
    "documentation",
    "issue",
    "changelog",
    "maintainer_confirmation",
}

ALLOWED_DECISIONS = {
    "pending",
    "accepted",
    "rejected",
}


def validate_oracle_record(record: dict) -> dict:
    """
    Validate the evidence and review metadata for an oracle record.

    This checks whether the review process has sufficient information.
    It does not prove that the expected behaviour is objectively correct.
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

    # A pending record does not need completed review metadata.
    if decision == "pending":
        return {
            "status": "pending_human_review",
            "reasons": [
                "Expected behaviour requires human review."
            ],
        }

    # Existing tests alone cannot independently establish the oracle.
    if source_type not in INDEPENDENT_SOURCE_TYPES:
        return {
            "status": "pending_human_review",
            "reasons": [
                "An independent evidence source is required "
                "for a final oracle decision."
            ],
        }

    # Final decisions require complete human review information.
    required_review_fields = [
        "reviewer",
        "rationale",
        "reviewed_at",
    ]

    missing_review = [
        field
        for field in required_review_fields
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

    # Require an ISO-format timestamp with timezone information.
    try:
        reviewed_at = datetime.fromisoformat(
            record["reviewed_at"]
        )

        if reviewed_at.tzinfo is None:
            raise ValueError("Timezone information is required.")

    except (TypeError, ValueError):
        return {
            "status": "pending_human_review",
            "reasons": [
                "reviewed_at must be a valid timezone-aware "
                "ISO 8601 timestamp."
            ],
        }

    return {
        "status": decision,
        "reasons": [],
    }
