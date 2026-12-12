from app.validation.oracle_validator import validate_oracle_record


def valid_record():
    return {
        "expected_behavior": (
            "An expense equal to the budget should be accepted."
        ),
        "source_type": "specification",
        "source_reference": "docs/budget_rules.md",
        "decision": "accepted",
        "reviewer": "reviewer_01",
        "rationale": (
            "The specification explicitly permits expenses "
            "equal to the budget."
        ),
        "reviewed_at": "2026-12-12T10:30:00+05:30",
    }


def test_accepts_complete_human_review():
    result = validate_oracle_record(valid_record())

    assert result["status"] == "accepted"
    assert result["reasons"] == []


def test_pending_review_stays_pending():
    record = valid_record()
    record["decision"] = "pending"

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"


def test_missing_provenance_is_insufficient():
    record = {
        "expected_behavior": "Equal expenses should be accepted.",
        "decision": "accepted",
    }

    result = validate_oracle_record(record)

    assert result["status"] == "insufficient_evidence"
    assert len(result["reasons"]) == 2


def test_rejected_expectation_is_recorded():
    record = valid_record()
    record["decision"] = "rejected"
    record["rationale"] = "The specification requires a strict limit."

    result = validate_oracle_record(record)

    assert result["status"] == "rejected"


def test_missing_reviewer_keeps_review_pending():
    record = valid_record()
    record["reviewer"] = ""

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"


def test_missing_rationale_keeps_review_pending():
    record = valid_record()
    record["rationale"] = ""

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"


def test_invalid_source_type_is_rejected():
    record = valid_record()
    record["source_type"] = "random_guess"

    result = validate_oracle_record(record)

    assert result["status"] == "insufficient_evidence"


def test_invalid_decision_is_rejected():
    record = valid_record()
    record["decision"] = "probably_correct"

    result = validate_oracle_record(record)

    assert result["status"] == "insufficient_evidence"


def test_existing_tests_alone_cannot_accept_oracle():
    record = valid_record()
    record["source_type"] = "existing_tests"
    record["source_reference"] = "tests/test_budget.py"

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"
    assert any(
        "independent evidence source" in reason
        for reason in result["reasons"]
    )


def test_missing_review_timestamp_keeps_review_pending():
    record = valid_record()
    record.pop("reviewed_at")

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"


def test_invalid_review_timestamp_keeps_review_pending():
    record = valid_record()
    record["reviewed_at"] = "not-a-valid-timestamp"

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"


def test_timestamp_without_timezone_keeps_review_pending():
    record = valid_record()
    record["reviewed_at"] = "2026-12-12T10:30:00"

    result = validate_oracle_record(record)

    assert result["status"] == "pending_human_review"
