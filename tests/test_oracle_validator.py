
from app.validation.oracle_validator import validate_oracle_record


def valid_record():
    return {
        "expected_behavior": (
            "An expense equal to the budget should be accepted."
        ),
        "source_type": "specification",
        "source_reference": "requirements.md#budget-boundary",
        "decision": "accepted",
        "reviewer": "human_reviewer",
        "rationale": (
            "The specification explicitly states that the "
            "expense may equal the budget."
        ),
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
