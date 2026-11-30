import unittest
from unittest.mock import patch

from app.cloner import GitManager


class TestGitManager(unittest.TestCase):

    @patch("app.cloner.git.Repo.clone_from")
    @patch("app.cloner.shutil.rmtree")
    @patch("app.cloner.os.path.exists", return_value=True)
    def test_python_311_uses_onerror(self, mock_exists, mock_rmtree, mock_clone):
        manager = GitManager("fake-url", "fake-path")

        with patch("app.cloner.sys.version_info", (3, 11)):
            manager.clone_repo()

        self.assertIn("onerror", mock_rmtree.call_args.kwargs)
        self.assertNotIn("onexc", mock_rmtree.call_args.kwargs)

    @patch("app.cloner.git.Repo.clone_from")
    @patch("app.cloner.shutil.rmtree")
    @patch("app.cloner.os.path.exists", return_value=True)
    def test_python_312_uses_onexc(self, mock_exists, mock_rmtree, mock_clone):
        manager = GitManager("fake-url", "fake-path")

        with patch("app.cloner.sys.version_info", (3, 12)):
            manager.clone_repo()

        self.assertIn("onexc", mock_rmtree.call_args.kwargs)
        self.assertNotIn("onerror", mock_rmtree.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()