import subprocess
from pathlib import Path

import pytest

from scope import is_test_path, run, to_posix


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "commit.gpgsign", "false")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "base")
    return tmp_path


def scope(repo: Path, *args: str) -> str:
    return run(["--cwd", str(repo), *args])


def test_scope_uncommitted_default(repo: Path) -> None:
    (repo / "src" / "app.py").write_text(
        "import json\n\ndef main():\n    return 2\n\ndef load_config(path):\n    return json.load(path)\n",
        encoding="utf-8",
    )
    (repo / "src" / "util.py").write_text("class Helper:\n    pass\n", encoding="utf-8")
    (repo / "src" / "staged.py").write_text("RATE = 5\n", encoding="utf-8")
    git(repo, "add", "src/staged.py")
    out = scope(repo)
    assert "uncommitted changes" in out
    assert "| src/app.py |" in out
    assert "| src/util.py (new) |" in out
    assert "| src/staged.py |" in out
    assert "`src/app.py:6` function `load_config`" in out
    assert "`src/util.py:1` class `Helper`" in out
    assert "`src/app.py:1` `import json`" in out
    assert "### src/app.py" in out


def test_scope_staged_only(repo: Path) -> None:
    (repo / "src" / "staged.py").write_text("def staged():\n    pass\n", encoding="utf-8")
    git(repo, "add", "src/staged.py")
    (repo / "src" / "app.py").write_text("def changed():\n    pass\n", encoding="utf-8")
    (repo / "loose.py").write_text("x = 1\n", encoding="utf-8")
    out = scope(repo, "--staged")
    assert "staged changes" in out
    assert "src/staged.py" in out
    assert "src/app.py" not in out
    assert "loose.py" not in out


def test_scope_since_ref_and_commit_range(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD").strip()
    git(repo, "checkout", "-q", "-b", "feature")
    (repo / "src" / "feature.py").write_text("def feature():\n    pass\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "feature")
    (repo / "src" / "second.py").write_text("def second():\n    pass\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "second")

    since = scope(repo, "--since", "main")
    assert "changes since main" in since
    assert "src/feature.py" in since and "src/second.py" in since

    first = git(repo, "rev-parse", "HEAD~1").strip()
    ranged = scope(repo, "--commits", f"{base}..{first}")
    assert "src/feature.py" in ranged
    assert "src/second.py" not in ranged


def test_scope_caps_and_reports_trimmed(repo: Path) -> None:
    for i in range(6):
        body = "".join(f"def f{i}_{n}():\n    return {n}\n" for n in range(40))
        (repo / "src" / f"m{i}.py").write_text(body, encoding="utf-8")
    out = scope(repo, "--max-files", "3", "--max-hunk-lines", "10", "--max-lines", "60")
    assert len(out.splitlines()) <= 60
    trimmed = out.split("## Trimmed", 1)[1]
    assert "3 files not shown (max 3)" in trimmed
    assert "hunks cut from" in trimmed or "total budget" in trimmed or "hunks not shown" in trimmed


def test_scope_skips_binary_files(repo: Path) -> None:
    (repo / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0binary")
    git(repo, "add", "logo.png")
    git(repo, "commit", "-q", "-m", "logo")
    (repo / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0changed")
    (repo / "new.bin").write_bytes(b"\0\1\2\3")
    out = scope(repo)
    assert "Binary files skipped: logo.png, new.bin" in out
    assert "| logo.png" not in out
    assert "### logo.png" not in out


def test_scope_marks_test_files(repo: Path) -> None:
    (repo / "tests").mkdir()
    (repo / "tests" / "test_app.py").write_text("def test_main():\n    pass\n", encoding="utf-8")
    out = scope(repo)
    assert "| tests/test_app.py (new) | 2 | 0 | python | yes |" in out
    assert "tests touched: 1" in out
    assert is_test_path("web/src/button.test.tsx")
    assert is_test_path("store/store_test.go")
    assert is_test_path("src/test/java/OrderServiceTest.java")
    assert not is_test_path("src/contest.py")


def test_scope_non_git_folder_fallback(tmp_path: Path) -> None:
    (tmp_path / "main.go").write_text("package main\n\nfunc main() {}\n", encoding="utf-8")
    out = run(["--cwd", str(tmp_path)])
    assert "not a git repository" in out
    assert "| main.go | 3 | 0 | go | no |" in out
    assert "`main.go:3` function `main`" in out


def test_paths_posix_on_windows() -> None:
    assert to_posix("src\\pkg\\app.py") == "src/pkg/app.py"
    assert is_test_path("tests\\unit\\test_app.py")


def test_scope_empty_changes(repo: Path) -> None:
    assert "No changes found." in scope(repo)
