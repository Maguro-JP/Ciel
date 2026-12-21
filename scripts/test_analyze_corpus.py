#!/usr/bin/env python3
"""analyze-corpus.py を、corpus が無い状態で確かめる。"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "analyze-corpus.py"


class EmptyCorpus(unittest.TestCase):
    def test_empty_corpus_exits_cleanly(self):
        with tempfile.TemporaryDirectory() as d:
            s = Path(d) / "scripts"
            s.mkdir()
            shutil.copy(SCRIPT, s / "analyze-corpus.py")
            r = subprocess.run([sys.executable, str(s / "analyze-corpus.py")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("空", r.stdout)


if __name__ == "__main__":
    unittest.main()
