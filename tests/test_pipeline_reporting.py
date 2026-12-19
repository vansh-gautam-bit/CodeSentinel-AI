
import json
from pathlib import Path

from app.analysis.test_analyzer import analyze_test_source
from app.execution.pipeline_executor import run_full_pipeline
from app.execution.report_writer import save_experiment_report

ROOT = Path(__file__).parent.parent

CASE_DIR = (
    ROOT / "benchmarks" / "cases" / "001_budget_boundary"
)


def test_pipeline_results_can_be_saved_as_json(tmp_path):
    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = """
def test_budget_boundary():
    assert is_within_budget(100, 100) is True
"""

    test_analysis = analyze_test_source(test_source)

    pipeline_result = run_full_pipeline(
        requirement_path=CASE_DIR / "requirement.md",
        implementation_analysis=implementation,
        test_analysis=test_analysis,
        implementation_file=CASE_DIR / "fixed.py",
    )

    output_path = tmp_path / "experiment_001.json"

    save_experiment_report(
        pipeline_result=pipeline_result,
        output_path=output_path,
        experiment_id="experiment_001",
    )

    report = json.loads(
        output_path.read_text(encoding="utf-8")
    )

    assert report["experiment_id"] == "experiment_001"
    assert report["generation"]["generated_test_count"] == 2
    assert report["execution"]["total_runs"] == 1
    assert report["execution"]["passed"] == 1
    assert report["overall_status"] == "completed"
