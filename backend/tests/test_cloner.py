
import unittest
from unittest.mock import patch

import app.cloner as cloner


class TestGitManagerCompatibility(unittest.TestCase):

    def check_rmtree_callback(self, version, expected_callback):
        manager = cloner.GitManager(
            "https://example.com/test.git",
            "test_clone"
        )

        with (
            patch.object(cloner.sys, "version_info", version),
            patch.object(cloner.os.path, "exists", return_value=True),
            patch.object(cloner.shutil, "rmtree") as mock_rmtree,
            patch.object(cloner.git.Repo, "clone_from")
        ):
            result = manager.clone_repo()

        self.assertTrue(result)
        self.assertEqual(
            mock_rmtree.call_args.kwargs,
            {expected_callback: manager._remove_readonly}
        )

    def test_python_311_uses_onerror(self):
        self.check_rmtree_callback((3, 11), "onerror")

    def test_python_312_and_newer_use_onexc(self):
        self.check_rmtree_callback((3, 12), "onexc")


if __name__ == "__main__":
    unittest.main()
