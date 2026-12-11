#!/usr/bin/env python3
"""run-tests.py が、テストのファイルを 1 本ずつ別の処理で動かすことと、CI がそれを呼ぶことを確かめる。

テストのファイルは、書いただけでは守りにならない。CI がどれも動かしていなかったので、テストが落ちても、だれも気づけなかった（B-059）。
同じ名前のファイル（test_hooks.py）が複数のスキルにあるので、ディレクトリ全体を 1 つの処理に集めると衝突する。
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "run-tests.py"
WORKFLOW = ROOT / ".github" / "workflows" / "validate.yml"

# 動いたことと、動いた処理の番号を、置き場に残すテスト。名前は 2 本とも同じで、置く場所だけが違う
PASSING = """import os, unittest
from pathlib import Path

class T(unittest.TestCase):
    def test_ok(self):
        Path(os.environ["RUN_TESTS_MARK"], "{mark}").write_text(str(os.getpid()))

if __name__ == "__main__":
    unittest.main()
"""
FAILING = """import unittest

class T(unittest.TestCase):
    def test_ng(self):
        self.assertEqual(1, 2, "わざと落とす")

if __name__ == "__main__":
    unittest.main()
"""


def git(root, *argv):
    subprocess.run(["git", "-C", str(root), *argv], check=True, capture_output=True)


class Runner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo with space"
        self.mark = Path(self.tmp.name) / "mark"
        self.root.mkdir()
        self.mark.mkdir()
        git(self.root, "init", "-q")
        self.addCleanup(self.tmp.cleanup)

    def put(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def run_tests(self, *argv):
        env = dict(os.environ, RUN_TESTS_MARK=str(self.mark))
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *argv],
                              capture_output=True, text=True, env=env)

    def test_same_name_files_each_run_in_their_own_process(self):
        self.put(".claude/skills/a/scripts/test_hooks.py", PASSING.format(mark="a"))
        self.put(".claude/skills/b/scripts/test_hooks.py", PASSING.format(mark="b"))
        git(self.root, "add", ".")
        r = self.run_tests()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.mark / "a").is_file() and (self.mark / "b").is_file(), r.stdout)
        self.assertNotEqual((self.mark / "a").read_text(), (self.mark / "b").read_text())
        self.assertIn("テスト 2 本", r.stdout)
        self.assertIn("落ちた 0", r.stdout)

    def test_one_failing_file_fails_the_run_and_the_rest_still_run(self):
        self.put("a/test_first.py", FAILING)
        self.put("b/test_second.py", PASSING.format(mark="second"))
        git(self.root, "add", ".")
        r = self.run_tests()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue((self.mark / "second").is_file(), "落ちた 1 本のあとのテストが動いていない")
        self.assertIn("落ちた 1", r.stdout)
        # 落ちたファイルの名前と、落ちた理由（テストの出力）が読める
        self.assertRegex(r.stdout, r"NG\s.*a/test_first\.py")
        self.assertIn("わざと落とす", r.stdout)

    def test_test_file_not_yet_added_to_git_is_run(self):
        # 書いたばかりで git add していないテストも、手元で動く。無視されている場所（.gitignore）は動かさない
        self.put(".gitignore", "ignored/\n")
        self.put("new/test_new.py", PASSING.format(mark="new"))
        self.put("ignored/test_ignored.py", FAILING)
        r = self.run_tests()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.mark / "new").is_file(), r.stdout)
        self.assertIn("テスト 1 本", r.stdout)

    def test_file_that_does_not_finish_is_stopped_and_counted_as_failed(self):
        # 終わらないテストは、ジョブの時間切れまで待たずに止め、どのファイルかを出して落とす
        self.put("a/test_slow.py", "import time\ntime.sleep(60)\n")
        git(self.root, "add", ".")
        r = self.run_tests("--timeout", "1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"NG\s.*a/test_slow\.py")
        self.assertIn("1 秒で終わらないので止めた", r.stdout)

    def test_no_test_file_is_not_reported_as_passed(self):
        # 1 本も見つからないのは、通ったのではなく、探し方が壊れている
        self.put("README.md", "x\n")
        git(self.root, "add", ".")
        r = self.run_tests()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class Wiring(unittest.TestCase):
    def test_ci_workflow_runs_the_tests(self):
        # validate.yml のジョブに、run-tests.py を動かす手順がある（コメントの行は数えない）
        lines = [ln for ln in WORKFLOW.read_text(encoding="utf-8").splitlines() if not ln.lstrip().startswith("#")]
        runs = [ln for ln in lines if re.search(r"\bscripts/run-tests\.py\b", ln)]
        self.assertTrue(runs, "validate.yml に scripts/run-tests.py を動かす手順が無い")


if __name__ == "__main__":
    unittest.main()
