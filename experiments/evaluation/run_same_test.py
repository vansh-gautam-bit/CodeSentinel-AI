
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Add project root before importing project modules.
sys.path.insert(0, str(ROOT))

from app.validation.oracle_validator import validate_oracle_record  # noqa: E402

CASE_DIR = ROOT / "benchmarks" / "cases" / "001_budget_boundary"
RESULT_DIR = ROOT / "benchmarks" / "results"

TEST_FILE = CASE_DIR / "test_same_artifact.py"
REQUIREMENT_FILE = CASE_DIR / "requirement.md"
BUGGY_FILE = CASE_DIR / "buggy.py"
FIXED_FILE = CASE_DIR / "fixed.py"


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify_result(return_code, output):
    if return_code == 0:
        return "passed"

    if "AssertionError" in output:
        return "assertion_failure"

    if any(error in output for error in [
        "ImportError",
        "ModuleNotFoundError",
        "Error collecting",
    ]):
        return "collection_or_import_error"

    return "execution_error"


def run_test(test_content, expected_test_hash, implementation, label):

    with tempfile.TemporaryDirectory(
        prefix=f"codesentinel_{label}_"
    ) as temp:

        workdir = Path(temp)

        # Both versions expose the same module name.
        shutil.copyfile(implementation, workdir / "target.py")

        # Copy the exact same test bytes.
        test_path = workdir / "test_same_artifact.py"
        test_path.write_bytes(test_content)

        # Verify the copied test against the original hash.
        copied_test_hash = sha256_file(test_path)
        test_unchanged = copied_test_hash == expected_test_hash

        if not test_unchanged:
            return {
                "version": label,
                "exit_code": None,
                "classification": "test_integrity_error",
                "test_sha256": copied_test_hash,
                "test_unchanged": False,
                "output": (
                    "The copied test file does not match "
                    "the original."
                ),
            }

        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "test_same_artifact.py",
                ],
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=30,
            )

            output = process.stdout + process.stderr

            return {
                "version": label,
                "exit_code": process.returncode,
                "classification": classify_result(
                    process.returncode, output
                ),
                "test_sha256": copied_test_hash,
                "test_unchanged": test_unchanged,
                "output": output,
            }

        except subprocess.TimeoutExpired:
            return {
                "version": label,
                "exit_code": None,
                "classification": "timeout",
                "test_sha256": copied_test_hash,
                "test_unchanged": test_unchanged,
                "output": "Execution exceeded 30 seconds.",
            }


def main():

    for path in [
    TEST_FILE,
    REQUIREMENT_FILE,
    BUGGY_FILE,
    FIXED_FILE,
    ]: 
        if not path.exists():
            raise FileNotFoundError(f"Missing file: {path}")

    test_content = TEST_FILE.read_bytes()
    test_hash = hashlib.sha256(test_content).hexdigest()

    requirement_content = REQUIREMENT_FILE.read_bytes()
    requirement_hash = hashlib.sha256(
        requirement_content
    ).hexdigest()

    buggy_result = run_test(
        test_content, test_hash, BUGGY_FILE, "buggy"
    )

    fixed_result = run_test(
        test_content, test_hash, FIXED_FILE, "fixed"
    )

    # Record expected behaviour and its current evidence source.
    # Existing tests alone cannot establish a final oracle decision.
    oracle_record = {
        "expected_behavior": (
            "An expense equal to the budget should be accepted."
        ),
        "source_type": "existing_tests",
        "source_reference": (
            "benchmarks/cases/001_budget_boundary/"
            "test_same_artifact.py"
        ),
        "decision": "pending",
    }

    # Validate the oracle using our stricter validation rules.
    oracle_validation = validate_oracle_record(oracle_record)

    # Verify that both implementations used identical test bytes.
    test_unchanged = (
        buggy_result["test_unchanged"]
        and fixed_result["test_unchanged"]
    )

    report = {
        "experiment_id": "001",
        "name": "Budget boundary validation",
        "timestamp": datetime.now(timezone.utc).isoformat(),

        "test_sha256": test_hash,
        "test_unchanged": test_unchanged,

        "experiment_integrity": (
            "verified" if test_unchanged else "failed"
        ),

        "requirement": {
            "requirement_id": "REQ-001",
            "file": (
                REQUIREMENT_FILE.resolve().relative_to(ROOT).as_posix()
                if REQUIREMENT_FILE.resolve().is_relative_to(ROOT)
                else REQUIREMENT_FILE.name
            ),
            "sha256": requirement_hash,
            "content": requirement_content.decode("utf-8"),
        },

        "buggy": buggy_result,
        "fixed": fixed_result,

        "oracle_record": oracle_record,
        "oracle_status": oracle_validation["status"],
        "oracle_validation": oracle_validation,
    }

    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULT_DIR / "experiment_001.json"

    output_file.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=4))
    print(f"\nReport saved to: {output_file}")


if __name__ == "__main__":
    main()
