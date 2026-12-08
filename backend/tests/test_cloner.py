
import unittest
from unittest.mock import patch

from app.cloner import GitManager


class TestGitManager(unittest.TestCase):

    def setUp(self):
        self.manager = GitManager(
            "https://example.com/repo.git",
            "test_clone"
        )

    @patch("app.cloner.git.Repo.clone_from")
    @patch("app.cloner.shutil.rmtree")
    @patch("app.cloner.os.path.exists", return_value=True)
    @patch("app.cloner.sys.version_info", (3, 12))
    def test_python_312_uses_onexc(
        self, mock_exists, mock_rmtree, mock_clone
    ):
        result = self.manager.clone_repo()

        self.assertTrue(result)
        self.assertIn("onexc", mock_rmtree.call_args.kwargs)
        self.assertNotIn("onerror", mock_rmtree.call_args.kwargs)

    @patch("app.cloner.git.Repo.clone_from")
    @patch("app.cloner.shutil.rmtree")
    @patch("app.cloner.os.path.exists", return_value=True)
    @patch("app.cloner.sys.version_info", (3, 11))
    def test_python_311_uses_onerror(
        self, mock_exists, mock_rmtree, mock_clone
    ):
        result = self.manager.clone_repo()

        self.assertTrue(result)
        self.assertIn("onerror", mock_rmtree.call_args.kwargs)
        self.assertNotIn("onexc", mock_rmtree.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
