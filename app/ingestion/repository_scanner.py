from pathlib import Path

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "build",
    "dist",
    "node_modules",
}


def scan_repository(repo_path: str) -> list[dict]:
    """
    Discover Python files in a repository.

    Returns file metadata without executing any repository code.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"Repository not found: {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Expected a directory: {root}")

    discovered_files = []

    for file_path in root.rglob("*.py"):
        if any(part in EXCLUDED_DIRS for part in file_path.parts):
            continue

        if file_path.is_symlink():
            continue

        discovered_files.append({
            "path": file_path.relative_to(root).as_posix(),
            "size_bytes": file_path.stat().st_size,
        })

    return sorted(discovered_files, key=lambda item: item["path"])