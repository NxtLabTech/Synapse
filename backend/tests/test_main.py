import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import main  # noqa: E402
from app.cloner import GitManager  # noqa: E402


client = TestClient(main.app)


def test_main_imports_gitmanager():
    assert main.GitManager is GitManager


def test_clone_endpoint_success():
    with patch.object(main, "GitManager", autospec=True) as mock_git_manager:
        mock_git_manager.return_value.clone_repo.return_value = True

        response = client.post("/clone", json={"url": "https://github.com/user/repo.git"})

    assert response.status_code == 200
    assert response.json() == {"message": "Successfully cloned the repository."}
    mock_git_manager.assert_called_once_with("https://github.com/user/repo.git", "./cloned_repo")
    mock_git_manager.return_value.clone_repo.assert_called_once_with()


def test_clone_endpoint_failure_returns_400():
    with patch.object(main, "GitManager", autospec=True) as mock_git_manager:
        mock_git_manager.return_value.clone_repo.return_value = False

        response = client.post("/clone", json={"url": "https://github.com/user/invalid.git"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Cloning failed. Please check the URL."}


def test_clone_endpoint_missing_url_returns_422():
    response = client.post("/clone", json={})

    assert response.status_code == 422
