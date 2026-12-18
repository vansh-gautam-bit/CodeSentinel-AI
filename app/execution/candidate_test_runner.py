import hashlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def run_candidate_tests(
    implementation_file: str | Path,
    generated_test_code: str,
    timeout_seconds: int = 15,
) -> dict:
    """
    Execute generated pytest code against a copied implementation.

    Uses a temporary working directory and a subprocess timeout.

    IMPORTANT:
    This provides temporary-directory isolation, not a secure
    sandbox for untrusted code.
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

        test_content = (
            "from target import *\n\n"
            + generated_test_code
        )

        test_path.write_text(
            test_content,
            encoding="utf-8",
        )

        written_test_content = test_path.read_bytes()
        test_artifact_sha256 = hashlib.sha256(
            written_test_content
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
                    str(test_path),
                ],
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )

            duration = time.monotonic() - start_time
            output = process.stdout + process.stderr

            if process.returncode == 0:
                status = "passed"
            elif "AssertionError" in output:
                status = "assertion_failure"
            elif (
                "ImportError" in output
                or "ModuleNotFoundError" in output
            ):
                status = "import_error"
            else:
                status = "execution_error"

            return {
                "status": status,
                "exit_code": process.returncode,
                "duration_seconds": round(duration, 4),
                "timed_out": False,
                "test_artifact_sha256": test_artifact_sha256,
                "output": output,
            }

        except subprocess.TimeoutExpired as error:
            duration = time.monotonic() - start_time

            return {
                "status": "timeout",
                "exit_code": None,
                "duration_seconds": round(duration, 4),
                "timed_out": True,
                "test_artifact_sha256": test_artifact_sha256,
                "output": (
                    error.stdout or b""
                ).decode("utf-8", errors="replace")
                if isinstance(error.stdout, bytes)
                else error.stdout or "",
            }
