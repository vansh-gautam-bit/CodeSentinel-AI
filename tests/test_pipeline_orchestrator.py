
import json

from app.orchestration.pipeline_orchestrator import (
    run_repository_pipeline,
)


def test_repository_pipeline_runs_end_to_end(tmp_path):
    repo = tmp_path / "repo"
    app = repo / "app"
    app.mkdir(parents=True)

    implementation = app / "budget.py"
    implementation.write_text(
        'def is_within_budget(amount, budget):\n'
        '    """Check whether an expense is within budget."""\n'
        '    return amount <= budget\n',
        encoding="utf-8",
    )

    tests = repo / "tests"
    tests.mkdir()

    (tests / "test_budget.py").write_text(
        "from app.budget import is_within_budget\n\n"
        "def test_budget_below_limit():\n"
        "    assert is_within_budget(50, 100) is True\n",
        encoding="utf-8",
    )

    requirement = repo / "requirement.md"
    requirement.write_text(
        "## Requirement ID\nREQ-TEST\n\n"
        "## Target Function\nis_within_budget\n\n"
        "## Oracle Status\npending_human_review\n\n"
        "## Boundary Conditions\n"
        "| Expense | Budget | Expected |\n"
        "|---|---|---|\n"
        "| 50 | 100 | true |\n"
        "| 100 | 100 | true |\n",
        encoding="utf-8",
    )

    output = repo / "results" / "experiment.json"

    result = run_repository_pipeline(
        repo_path=repo,
        requirement_path=requirement,
        output_path=output,
        experiment_id="integration_test_001",
    )

    assert result["repository_analysis"]["failed_files"] == 0
    assert result["pipeline"]["generation"]["generated_test_count"] > 0
    assert result["pipeline"]["execution"]["total_runs"] > 0
    assert result["report"]["status"] == "saved"

    report = json.loads(output.read_text(encoding="utf-8"))

    assert report["experiment_id"] == "integration_test_001"
    assert report["requirement"]["requirement_id"] == "REQ-TEST"
