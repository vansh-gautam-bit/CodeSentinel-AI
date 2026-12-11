import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

CASE_DIR = ROOT / "benchmarks" / "cases" / "001_budget_boundary"
RESULT_DIR = ROOT / "benchmarks" / "results"

TEST_FILE = CASE_DIR / "test_same_artifact.py"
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

def run_test(test_content, implementation, label):

    with tempfile.TemporaryDirectory(
        prefix=f"codesentinel_{label}_"
    ) as temp:

        workdir = Path(temp)

        # Both versions expose the same module name.
        shutil.copyfile(implementation, workdir / "target.py")

        # Copy the exact same test bytes.
        test_path = workdir / "test_same_artifact.py"
        test_path.write_bytes(test_content)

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
                "output": output,
            }

        except subprocess.TimeoutExpired:
            return {
                "version": label,
                "exit_code": None,
                "classification": "timeout",
                "output": "Execution exceeded 30 seconds.",
            }


def main():

    for path in [TEST_FILE, BUGGY_FILE, FIXED_FILE]:
        if not path.exists():
            raise FileNotFoundError(f"Missing file: {path}")

    test_content = TEST_FILE.read_bytes()
    test_hash = hashlib.sha256(test_content).hexdigest()

    buggy_result = run_test(
        test_content, BUGGY_FILE, "buggy"
    )

    fixed_result = run_test(
        test_content, FIXED_FILE, "fixed"
    )

    report = {
        "experiment_id": "001",
        "name": "Budget boundary validation",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "test_sha256": test_hash,
        "test_unchanged": True,
        "buggy": buggy_result,
        "fixed": fixed_result,
        "oracle_status": "pending_human_review",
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
