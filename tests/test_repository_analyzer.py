from app.orchestration.repository_analyzer import analyze_repository


def test_analyzes_python_files(tmp_path):
    (tmp_path / "main.py").write_text(
        "import math\n\ndef calculate(x):\n    return math.sqrt(x)",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["total_files"] == 1
    assert result["analyzed_files"] == 1
    assert result["failed_files"] == 0
    assert result["files"][0]["analysis"]["functions"][0]["name"] == "calculate"


def test_handles_invalid_python_syntax(tmp_path):
    (tmp_path / "valid.py").write_text(
        "x = 10",
        encoding="utf-8",
    )

    (tmp_path / "invalid.py").write_text(
        "def broken(:",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["total_files"] == 2
    assert result["analyzed_files"] == 1
    assert result["failed_files"] == 1
    assert result["errors"][0]["error_type"] == "SyntaxError"


def test_handles_empty_repository(tmp_path):
    result = analyze_repository(str(tmp_path))

    assert result["total_files"] == 0
    assert result["analyzed_files"] == 0
    assert result["failed_files"] == 0


def test_analyzes_nested_python_files(tmp_path):
    nested_dir = tmp_path / "src"
    nested_dir.mkdir()

    (nested_dir / "utils.py").write_text(
        "def add(a, b):\n    return a + b",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["analyzed_files"] == 1
    assert result["files"][0]["path"] == "src/utils.py"