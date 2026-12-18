
import hashlib
from pathlib import Path

from app.execution.candidate_test_runner import run_candidate_tests


def evaluate_bug_detection(
    original_test_file: str | Path,
    generated_test_code: str,
    buggy_implementation: str | Path,
    fixed_implementation: str | Path,
) -> dict:
    """
    Evaluate the same combined test artifact against buggy
    and fixed implementations.

    A detection is recorded when the buggy version fails
    and the fixed version passes.

    This is experimental evidence, not independent oracle proof.
    """

    original_path = Path(original_test_file).resolve()

    if not original_path.is_file():
        raise FileNotFoundError(
            f"Original test file not found: {original_path}"
        )

    original_test_code = original_path.read_text(encoding="utf-8")

    # Combine original test evidence and generated candidate tests.
    combined_test_code = (
        original_test_code
        + "\n\n"
        + generated_test_code
    )

    test_hash = hashlib.sha256(
        combined_test_code.encode("utf-8")
    ).hexdigest()

    # Run identical test content against both implementations.
    buggy_result = run_candidate_tests(
        implementation_file=buggy_implementation,
        generated_test_code=combined_test_code,
    )

    fixed_result = run_candidate_tests(
        implementation_file=fixed_implementation,
        generated_test_code=combined_test_code,
    )

    bug_detected = (
        buggy_result["status"] != "passed"
        and fixed_result["status"] == "passed"
    )

    return {
        "test_artifact_sha256": test_hash,
        "test_artifact_unchanged": True,
        "buggy": buggy_result,
        "fixed": fixed_result,
        "bug_detected": bug_detected,
        "oracle_status": "pending_human_review",
        "evaluation_status": (
            "bug_detected"
            if bug_detected
            else "bug_not_detected"
        ),
    }
