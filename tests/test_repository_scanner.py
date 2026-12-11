import pytest

from app.ingestion.repository_scanner import scan_repository


def test_discovers_python_files(tmp_path):
    (tmp_path / "main.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / "utils.py").write_text("x = 10", encoding="utf-8")

    result = scan_repository(str(tmp_path))

    paths = [item["path"] for item in result]

    assert "main.py" in paths
    assert "utils.py" in paths


def test_ignores_excluded_directories(tmp_path):
    source_dir = tmp_path / "src"
    cache_dir = tmp_path / "__pycache__"

    source_dir.mkdir()
    cache_dir.mkdir()

    (source_dir / "app.py").write_text("x = 1", encoding="utf-8")
    (cache_dir / "cached.py").write_text("x = 2", encoding="utf-8")

    result = scan_repository(str(tmp_path))

    paths = [item["path"] for item in result]

    assert "src/app.py" in paths
    assert not any("__pycache__" in path for path in paths)


def test_returns_file_size(tmp_path):
    content = "print('hello')"
    file_path = tmp_path / "main.py"
    file_path.write_text(content, encoding="utf-8")

    result = scan_repository(str(tmp_path))

    assert result[0]["size_bytes"] == file_path.stat().st_size


def test_returns_relative_paths(tmp_path):
    nested_dir = tmp_path / "src"
    nested_dir.mkdir()

    (nested_dir / "main.py").write_text("x = 1", encoding="utf-8")

    result = scan_repository(str(tmp_path))

    assert result[0]["path"] == "src/main.py"


def test_missing_repository_raises_error(tmp_path):
    missing_path = tmp_path / "does_not_exist"

    with pytest.raises(FileNotFoundError):
        scan_repository(str(missing_path))


def test_rejects_file_instead_of_directory(tmp_path):
    file_path = tmp_path / "not_a_folder.py"
    file_path.write_text("x = 1", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        scan_repository(str(file_path))