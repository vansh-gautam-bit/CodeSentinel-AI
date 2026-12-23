
from pathlib import Path

from app.execution.candidate_test_runner import run_candidate_tests

INCONCLUSIVE_STATUSES = {
    "inconclusive",
    "inconclusive_timeout",
    "inconclusive_execution_error",
    "integrity_failed",
}


def _evaluate_artifact(
    test_code: str,
    buggy_implementation: str | Path,
    fixed_implementation: str | Path,
) -> dict:
    """Evaluate one identical test artifact against both implementations."""

    buggy_result = run_candidate_tests(
        implementation_file=buggy_implementation,
        generated_test_code=test_code,
    )

    fixed_result = run_candidate_tests(
        implementation_file=fixed_implementation,
        generated_test_code=test_code,
    )

    buggy_hash = buggy_result.get("test_artifact_sha256")
    fixed_hash = fixed_result.get("test_artifact_sha256")

    artifact_unchanged = (
        buggy_hash is not None
        and fixed_hash is not None
        and buggy_hash == fixed_hash
    )

    fixed_cases = {
        case["test_id"]: case
        for case in fixed_result.get("test_cases", [])
    }

    paired_test_results = []

    for buggy_case in buggy_result.get("test_cases", []):
        fixed_case = fixed_cases.get(buggy_case["test_id"])

        if fixed_case is None:
            continue

        defect_signal = (
            buggy_case["status"] == "assertion_failure"
            and fixed_case["status"] == "passed"
        )

        paired_test_results.append({
            "test_id": buggy_case["test_id"],
            "buggy_status": buggy_case["status"],
            "fixed_status": fixed_case["status"],
            "defect_signal": defect_signal,
            "buggy_details": buggy_case.get("details", ""),
            "fixed_details": fixed_case.get("details", ""),
        })

    bug_detected = (
        artifact_unchanged
        and any(
            case["defect_signal"]
            for case in paired_test_results
        )
    )

    if not artifact_unchanged:
        evaluation_status = "integrity_failed"
    elif bug_detected:
        evaluation_status = "bug_detected"
    elif (
        buggy_result["status"] == "timeout"
        or fixed_result["status"] == "timeout"
    ):
        evaluation_status = "inconclusive_timeout"
    elif (
        buggy_result["status"] in {
            "import_error",
            "collection_error",
            "execution_error",
        }
        or fixed_result["status"] in {
            "import_error",
            "collection_error",
            "execution_error",
        }
    ):
        evaluation_status = "inconclusive_execution_error"
    elif (
        buggy_result["status"] == "passed"
        and fixed_result["status"] == "passed"
    ):
        evaluation_status = "bug_not_detected"
    else:
        evaluation_status = "inconclusive"

    return {
        "test_artifact_sha256": buggy_hash,
        "test_artifact_unchanged": artifact_unchanged,
        "buggy": buggy_result,
        "fixed": fixed_result,
        "paired_test_results": paired_test_results,
        "bug_detected": bug_detected,
        "evaluation_status": evaluation_status,
        "oracle_status": "pending_human_review",
    }


def evaluate_bug_detection(
    original_test_file: str | Path,
    generated_test_code: str,
    buggy_implementation: str | Path,
    fixed_implementation: str | Path,
) -> dict:
    """Evaluate original, generated-only, and combined test artifacts."""

    original_path = Path(original_test_file).resolve()

    if not original_path.is_file():
        raise FileNotFoundError(
            f"Original test file not found: {original_path}"
        )

    original_test_code = original_path.read_text(encoding="utf-8")

    original_evaluation = _evaluate_artifact(
        test_code=original_test_code,
        buggy_implementation=buggy_implementation,
        fixed_implementation=fixed_implementation,
    )

    generated_evaluation = None
    combined_evaluation = None

    if generated_test_code.strip():
        generated_evaluation = _evaluate_artifact(
            test_code=generated_test_code,
            buggy_implementation=buggy_implementation,
            fixed_implementation=fixed_implementation,
        )

        combined_evaluation = _evaluate_artifact(
            test_code=original_test_code + "\n\n" + generated_test_code,
            buggy_implementation=buggy_implementation,
            fixed_implementation=fixed_implementation,
        )

    comparisons = {
        "existing_tests": original_evaluation,
        "generated_tests": generated_evaluation,
        "combined_tests": combined_evaluation,
    }

    integrity_verified = all(
        comparison is None
        or comparison["test_artifact_unchanged"]
        for comparison in comparisons.values()
    )

    original_detected = original_evaluation["bug_detected"]

    generated_detected = (
        generated_evaluation is not None
        and generated_evaluation["bug_detected"]
    )

    combined_detected = (
        combined_evaluation is not None
        and combined_evaluation["bug_detected"]
    )

    # Detection attribution follows incremental value:
    # original tests first, then generated-only, then combined.
    if original_detected:
        detection_source = "original_tests"
    elif generated_detected:
        detection_source = "generated_tests"
    elif combined_detected:
        detection_source = "combined_tests"
    else:
        detection_source = "not_detected"

    bug_detected = detection_source != "not_detected"

    evaluated_comparisons = [
        comparison
        for comparison in comparisons.values()
        if comparison is not None
    ]

    inconclusive_comparisons = [
        comparison
        for comparison in evaluated_comparisons
        if comparison["evaluation_status"] in INCONCLUSIVE_STATUSES
    ]

    # A successful detection is retained even if another comparison
    # is inconclusive. The report explicitly exposes partial evaluation.
    if not integrity_verified:
        overall_evaluation_status = "inconclusive"
    elif bug_detected:
        overall_evaluation_status = (
            "bug_detected_with_inconclusive_comparisons"
            if inconclusive_comparisons
            else "bug_detected"
        )
    elif inconclusive_comparisons:
        overall_evaluation_status = "inconclusive"
    else:
        overall_evaluation_status = "bug_not_detected"

    # A benchmark represents one defect target, not one defect per
    # comparison group. Count the unique detection once.
    unique_defects_detected = int(bug_detected)

    return {
        "status": overall_evaluation_status,
        "evaluation_status": overall_evaluation_status,
        "bug_detected": bug_detected,
        "detection_source": detection_source,
        "original_artifact_bug_detected": original_detected,
        "generated_candidate_bug_detected": generated_detected,
        "combined_artifact_bug_detected": combined_detected,
        "detected_count": unique_defects_detected,
        "unique_defects_detected": unique_defects_detected,
        "evaluated_count": len(evaluated_comparisons),
        "inconclusive_count": len(inconclusive_comparisons),
        "comparisons": comparisons,
        "test_artifact_unchanged": integrity_verified,
        "oracle_status": "pending_human_review",
    }
