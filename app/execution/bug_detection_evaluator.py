
import hashlib
import os
from pathlib import Path

from app.execution.candidate_test_runner import run_candidate_tests


def calculate_sha256(content: str) -> str:
    """Calculate SHA-256 hash of test artifact content."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def evaluate_bug_detection(
    original_test_file: str | Path,
    generated_test_code: str,
    buggy_implementation: str | Path,
    fixed_implementation: str | Path,
) -> dict:
    """Evaluate identical test artifacts against buggy and fixed code."""

    original_path = Path(original_test_file).resolve()

    if not original_path.is_file():
        raise FileNotFoundError(
            f"Original test file not found: {original_path}"
        )

    original_test_code = original_path.read_text(encoding="utf-8")

    combined_test_code = (
        original_test_code
        + "\n\n"
        + generated_test_code
    )

    test_content = (
        "from target import *\n\n"
        + combined_test_code
    )

    platform_test_content = test_content.replace(
        "\n",
        os.linesep,
    )

    original_hash = calculate_sha256(platform_test_content)

    buggy_result = run_candidate_tests(
        implementation_file=buggy_implementation,
        generated_test_code=combined_test_code,
    )

    buggy_hash = buggy_result.get("test_artifact_sha256")

    fixed_result = run_candidate_tests(
        implementation_file=fixed_implementation,
        generated_test_code=combined_test_code,
    )

    fixed_hash = fixed_result.get("test_artifact_sha256")

    artifact_unchanged = (
        buggy_hash is not None
        and fixed_hash is not None
        and buggy_hash == fixed_hash
        and buggy_hash == original_hash
    )

    bug_detected = (
        artifact_unchanged
        and buggy_result["status"] != "passed"
        and fixed_result["status"] == "passed"
    )

    return {
        "test_artifact_sha256": original_hash,
        "test_artifact_unchanged": artifact_unchanged,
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
