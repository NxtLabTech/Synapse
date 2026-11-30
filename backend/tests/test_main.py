import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import main
from app.cloner import GitManager


class TestBackendStartupAndClone(unittest.TestCase):
    def test_main_imports_git_manager(self):
        self.assertIsInstance(main.app, FastAPI)
        self.assertIs(main.GitManager, GitManager)

    def test_clone_repository_success(self):
        with patch.object(GitManager, "clone_repo", return_value=True) as mock_clone:
            result = asyncio.run(
                main.clone_repository(
                    main.RepoRequest(url="https://github.com/example/repo.git")
                )
            )

        mock_clone.assert_called_once_with()
        self.assertEqual(result, {"message": "Successfully cloned the repository."})

    def test_clone_repository_invalid_url_raises_400(self):
        with patch.object(GitManager, "clone_repo", return_value=False) as mock_clone:
            with self.assertRaises(HTTPException) as ctx:
                asyncio.run(
                    main.clone_repository(main.RepoRequest(url="not-a-valid-url"))
                )

        mock_clone.assert_called_once_with()
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertEqual(ctx.exception.detail, "Cloning failed. Please check the URL.")

    def test_repo_request_requires_url(self):
        with self.assertRaises(ValidationError):
            main.RepoRequest()


if __name__ == "__main__":
    unittest.main()
