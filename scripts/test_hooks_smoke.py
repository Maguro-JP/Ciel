#!/usr/bin/env python3
"""hooks-smoke.py の引数チェックを確かめる。"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "hooks-smoke.py"


def run(*argv):
    return subprocess.run([sys.executable, str(SCRIPT), *argv], capture_output=True, text=True)


class RootOption(unittest.TestCase):
    def test_root_without_value_is_a_clean_error(self):
        # 値の無い --root で IndexError の Traceback を出さず、使い方の誤りとして終わる
        r = run("--root")
        self.assertNotIn("Traceback", r.stderr)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--root", r.stderr)

    def test_root_with_value_still_works(self):
        with tempfile.TemporaryDirectory() as d:
            settings = Path(d) / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            settings.write_text(json.dumps({"hooks": {}}), encoding="utf-8")
            r = run("--root", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("フックの誤り 0", r.stdout)


if __name__ == "__main__":
    unittest.main()
