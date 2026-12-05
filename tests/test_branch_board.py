import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'branch_board.py'
sys.path.insert(0, str(ROOT))
from branch_board import status, worktrees  # noqa: E402


def run_git(cwd, *args):
    subprocess.run(['git', '-C', str(cwd), *args], check=True, capture_output=True)


@unittest.skipUnless(shutil.which('git'), '需要 git')
class WorktreeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / 'repo'
        self.repo.mkdir()
        run_git(self.repo, 'init', '-q', '-b', 'main')
        run_git(self.repo, '-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-q', '--allow-empty', '-m', 'init')

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_single_clean_worktree(self):
        entries = list(worktrees(self.repo))
        self.assertEqual(len(entries), 1)
        self.assertEqual(status(entries[0]), 'clean')

    def test_changed_worktree(self):
        (self.repo / 'new.txt').write_text('x')
        self.assertEqual(status(list(worktrees(self.repo))[0]), 'changed')

    def test_lists_extra_worktree_and_branch(self):
        extra = Path(self.tmp.name) / 'extra'
        run_git(self.repo, 'worktree', 'add', '-q', '-b', 'feature', str(extra))
        out = self.cli(str(self.repo)).stdout
        self.assertIn('2 个工作树', out)
        self.assertIn('feature', out)

    def test_detached_head_is_labelled(self):
        run_git(self.repo, 'checkout', '-q', '--detach')
        self.assertIn('(detached)', self.cli(str(self.repo)).stdout)

    def test_not_a_repository(self):
        plain = Path(self.tmp.name) / 'plain'
        plain.mkdir()
        result = self.cli(str(plain))
        self.assertEqual(result.returncode, 1)
        self.assertIn('不是 Git 仓库', result.stderr)

    def test_missing_directory(self):
        result = self.cli(str(Path(self.tmp.name) / 'nope'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('找不到目录', result.stderr)


if __name__ == '__main__':
    unittest.main()
