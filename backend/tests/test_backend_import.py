import unittest

from main import GitManager
from app.cloner import GitManager as ClonerGitManager


class TestBackendImport(unittest.TestCase):
    def test_main_imports_git_manager_from_cloner(self):
        self.assertIs(GitManager, ClonerGitManager)


if __name__ == "__main__":
    unittest.main()
