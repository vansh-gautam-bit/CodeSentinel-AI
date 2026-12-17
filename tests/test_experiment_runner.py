
import json

from experiments.evaluation import run_same_test as runner


def setup_experiment(tmp_path, monkeypatch):
    """Create an isolated experiment using temporary files."""

    case_dir = tmp_path / "case"
    result_dir = tmp_path / "results"

    case_dir.mkdir()

    test_file = case_dir / "test_same_artifact.py"
    requirement_file = case_dir / "requirement.md"
    buggy_file = case_dir / "buggy.py"
    fixed_file = case_dir / "fixed.py"

    requirement_file.write_text(
    """
    # Requirement: Budget Boundary
    ## Requirement ID
REQ-001

## Expected Behaviour
An expense equal to the budget should be accepted.
""",
    encoding="utf-8",
)

    # Both implementations expose the same function.
    buggy_file.write_text(
    "def is_within_budget(expense, budget):\n"
    "    return expense < budget\n",
    encoding="utf-8",
    )
    fixed_file.write_text(
    "def is_within_budget(expense, budget):\n"
    "    return expense <= budget\n",
    encoding="utf-8",
)

    # The exact same test will run against both implementations.
    test_file.write_text(
        """
from target import is_within_budget


def test_expense_equal_to_budget():
    assert is_within_budget(100, 100) is True
""",
        encoding="utf-8",
    )

    # Redirect the runner to our temporary benchmark.
    monkeypatch.setattr(runner, "CASE_DIR", case_dir)
    monkeypatch.setattr(runner, "RESULT_DIR", result_dir)
    monkeypatch.setattr(runner, "REQUIREMENT_FILE", requirement_file)
    monkeypatch.setattr(runner, "TEST_FILE", test_file)
    monkeypatch.setattr(runner, "BUGGY_FILE", buggy_file)
    monkeypatch.setattr(runner, "FIXED_FILE", fixed_file)

    return result_dir


def test_experiment_detects_buggy_and_fixed_versions(
    tmp_path, monkeypatch, capsys
):
    result_dir = setup_experiment(tmp_path, monkeypatch)

    runner.main()

    report = json.loads(
        (result_dir / "experiment_001.json").read_text(
            encoding="utf-8"
        )
    )

    assert report["buggy"]["classification"] == "assertion_failure"
    assert report["fixed"]["classification"] == "passed"


def test_experiment_uses_identical_test_bytes(
    tmp_path, monkeypatch, capsys
):
    result_dir = setup_experiment(tmp_path, monkeypatch)

    runner.main()

    report = json.loads(
        (result_dir / "experiment_001.json").read_text(
            encoding="utf-8"
        )
    )

    assert report["test_unchanged"] is True
    assert report["experiment_integrity"] == "verified"

    assert (
        report["buggy"]["test_sha256"]
        == report["fixed"]["test_sha256"]
        == report["test_sha256"]
    )


def test_oracle_remains_pending_with_existing_test_evidence(
    tmp_path, monkeypatch, capsys
):
    result_dir = setup_experiment(tmp_path, monkeypatch)

    runner.main()

    report = json.loads(
        (result_dir / "experiment_001.json").read_text(
            encoding="utf-8"
        )
    )

    assert report["oracle_record"]["source_type"] == "existing_tests"
    assert report["oracle_status"] == "pending_human_review"
    assert (
        report["oracle_validation"]["status"]
        == "pending_human_review"
    )


def test_experiment_report_is_saved(
    tmp_path, monkeypatch, capsys
):
    result_dir = setup_experiment(tmp_path, monkeypatch)

    runner.main()

    output_file = result_dir / "experiment_001.json"

    assert output_file.exists()

    report = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert report["experiment_id"] == "001"
    assert report["name"] == "Budget boundary validation"
    assert "timestamp" in report

def test_experiment_report_links_requirement_to_results(
    tmp_path, monkeypatch, capsys
):
    result_dir = setup_experiment(tmp_path, monkeypatch)

    runner.main()

    report = json.loads(
        (result_dir / "experiment_001.json").read_text(
            encoding="utf-8"
        )
    )

    requirement = report["requirement"]

    assert requirement["requirement_id"] == "REQ-001"
    assert requirement["file"].endswith("requirement.md")
    assert requirement["sha256"]
    assert "An expense equal to the budget" in requirement["content"]
    assert report["oracle_status"] == "pending_human_review"