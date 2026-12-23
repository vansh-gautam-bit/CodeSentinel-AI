
import hashlib
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path


def _read_test_results(xml_path: Path) -> list[dict]:
    """Read individual pytest outcomes from JUnit XML."""

    if not xml_path.is_file():
        return []

    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError:
        return []

    test_cases = []

    for case in root.iter("testcase"):
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")

        if failure is not None:
            status = "assertion_failure"
            details = failure.get("message", "") + "\n" + (
                failure.text or ""
            )
        elif error is not None:
            status = "execution_error"
            details = error.get("message", "") + "\n" + (
                error.text or ""
            )
        elif skipped is not None:
            status = "skipped"
            details = skipped.get("message", "") + "\n" + (
                skipped.text or ""
            )
        else:
            status = "passed"
            details = ""

        classname = case.get("classname", "")
        name = case.get("name", "")

        test_cases.append({
            "test_id": f"{classname}::{name}",
            "name": name,
            "classname": classname,
            "status": status,
            "details": details.strip(),
        })

    return test_cases


def run_candidate_tests(
    implementation_file: str | Path,
    generated_test_code: str,
    timeout_seconds: int = 15,
) -> dict:
    """
    Execute pytest code against a copied implementation.

    Temporary-directory isolation is not a secure sandbox.
    """

    implementation_path = Path(implementation_file).resolve()

    if not implementation_path.is_file():
        raise FileNotFoundError(
            f"Implementation file not found: {implementation_path}"
        )

    if timeout_seconds <= 0:
        raise ValueError("Timeout must be greater than zero")

    with tempfile.TemporaryDirectory(
        prefix="codesentinel_candidate_"
    ) as temporary_directory:

        workdir = Path(temporary_directory)

        target_path = workdir / "target.py"
        target_path.write_bytes(implementation_path.read_bytes())

        test_path = workdir / "test_generated.py"
        xml_path = workdir / "pytest_results.xml"

        test_content = (
            "from target import *\n\n"
            + generated_test_code
        )

        test_path.write_text(
            test_content,
            encoding="utf-8",
            newline="",
        )

        test_artifact_sha256 = hashlib.sha256(
            test_path.read_bytes()
        ).hexdigest()

        start_time = time.monotonic()

        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-m",
                    "pytest",
                    "-q",
                    f"--junitxml={xml_path}",
                    str(test_path),
                ],
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )

            duration = time.monotonic() - start_time
            output = process.stdout + process.stderr
            test_cases = _read_test_results(xml_path)

            failures = sum(
                case["status"] == "assertion_failure"
                for case in test_cases
            )
            errors = sum(
                case["status"] == "execution_error"
                for case in test_cases
            )
            skipped = sum(
                case["status"] == "skipped"
                for case in test_cases
            )
            passed = sum(
                case["status"] == "passed"
                for case in test_cases
            )

            if errors:
                status = "execution_error"
            elif failures:
                status = "assertion_failure"
            elif skipped and not passed:
                status = "skipped"
            elif process.returncode == 0 and test_cases:
                status = "passed"
            elif (
                "ERROR collecting" in output
                or "no tests ran" in output
            ):
                status = "collection_error"
            else:
                status = "execution_error"

            return {
                "status": status,
                "exit_code": process.returncode,
                "duration_seconds": round(duration, 4),
                "timed_out": False,
                "test_artifact_sha256": test_artifact_sha256,
                "test_count": len(test_cases),
                "passed_count": passed,
                "failed_count": failures,
                "error_count": errors,
                "skipped_count": skipped,
                "test_cases": test_cases,
                "output": output,
            }

        except subprocess.TimeoutExpired as error:
            duration = time.monotonic() - start_time

            stdout = error.stdout or ""
            stderr = error.stderr or ""

            if isinstance(stdout, bytes):
                stdout = stdout.decode("utf-8", errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode("utf-8", errors="replace")

            return {
                "status": "timeout",
                "exit_code": None,
                "duration_seconds": round(duration, 4),
                "timed_out": True,
                "test_artifact_sha256": test_artifact_sha256,
                "test_count": 0,
                "passed_count": 0,
                "failed_count": 0,
                "error_count": 0,
                "skipped_count": 0,
                "test_cases": [],
                "output": stdout + stderr,
            }
