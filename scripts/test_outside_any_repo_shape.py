#!/usr/bin/env python3
"""4 つのフックの outside_any_repo が同じ形であることを確かめるテスト。

スキルは別々に配られるので、共通の部品には寄せず、同じ形の写しを置いている。
写しが少しずつずれると、同じ場面で出る・出ないが変わるため、関数ごと比べる。
"""
import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = [
    ".claude/skills/ui-design/hooks/ui_nudge.py",
    ".claude/skills/desktop-app/hooks/no_browser.py",
    ".claude/skills/common-sense/hooks/memory_nudge.py",
    ".claude/skills/code-check/hooks/code_nudge.py",
]


def shape(rel: str) -> str:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "outside_any_repo":
            return ast.dump(node)
    raise AssertionError(f"{rel} に outside_any_repo がありません")


class OutsideAnyRepoShape(unittest.TestCase):
    def test_all_copies_are_identical(self):
        base = shape(HOOKS[0])
        for rel in HOOKS[1:]:
            self.assertEqual(base, shape(rel), f"{rel} の outside_any_repo が {HOOKS[0]} と違います")


if __name__ == "__main__":
    sys.exit(unittest.main())
