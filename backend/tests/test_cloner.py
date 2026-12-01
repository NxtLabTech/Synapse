import os
import shutil
import stat
import sys
from pathlib import Path
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import cloner  # noqa: E402
from app.cloner import GitManager  # noqa: E402


def test_clone_repo_removes_existing_readonly_directory(tmp_path):
    target_dir = tmp_path / "cloned_repo"
    target_dir.mkdir()
    readonly_file = target_dir / "readonly.txt"
    readonly_file.write_text("locked", encoding="utf-8")
    os.chmod(readonly_file, stat.S_IREAD)

    manager = GitManager("https://github.com/user/repo.git", str(target_dir))

    with patch("app.cloner.git.Repo.clone_from") as mock_clone:
        result = manager.clone_repo()

    assert result is True
    assert not target_dir.exists()
    mock_clone.assert_called_once_with("https://github.com/user/repo.git", str(target_dir))


def test_clone_repo_uses_onerror_on_python_311(tmp_path):
    target_dir = tmp_path / "cloned_repo"
    target_dir.mkdir()
    manager = GitManager("https://github.com/user/repo.git", str(target_dir))

    recorded_calls = []
    orig_rmtree = shutil.rmtree

    def python_311_rmtree(path, ignore_errors=False, onerror=None):
        recorded_calls.append((path, onerror))
        orig_rmtree(path, ignore_errors=ignore_errors)

    with (
        patch.object(cloner.sys, "version_info", (3, 11, 9)),
        patch("app.cloner.shutil.rmtree", side_effect=python_311_rmtree),
        patch("app.cloner.git.Repo.clone_from"),
    ):
        result = manager.clone_repo()

    assert result is True
    assert recorded_calls == [(str(target_dir), manager._remove_readonly)]


def test_clone_repo_uses_onexc_on_python_312_plus(tmp_path):
    target_dir = tmp_path / "cloned_repo"
    target_dir.mkdir()
    manager = GitManager("https://github.com/user/repo.git", str(target_dir))

    with (
        patch.object(cloner.sys, "version_info", (3, 12, 0)),
        patch("app.cloner.shutil.rmtree") as mock_rmtree,
        patch("app.cloner.git.Repo.clone_from"),
    ):
        result = manager.clone_repo()

    assert result is True
    mock_rmtree.assert_called_once_with(str(target_dir), onexc=manager._remove_readonly)


def test_clone_repo_returns_false_on_invalid_url(tmp_path):
    target_dir = tmp_path / "cloned_repo"
    manager = GitManager("https://invalid.example.com/nonexistent.git", str(target_dir))

    with patch("app.cloner.git.Repo.clone_from", side_effect=RuntimeError("clone failed")):
        result = manager.clone_repo()

    assert result is False


def test_remove_readonly_ignores_unrecoverable_error(tmp_path):
    missing_path = tmp_path / "does_not_exist"
    manager = GitManager("https://github.com/user/repo.git", str(tmp_path))

    # Should not raise when chmod or func fails on an invalid/missing path
    manager._remove_readonly(os.remove, str(missing_path), None)
