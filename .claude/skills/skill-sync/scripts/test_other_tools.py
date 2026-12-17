#!/usr/bin/env python3
"""other_tools.py（ほかの AI のツール向けの、スキルの置き場と AGENTS.md の節）のテスト。

確かめること:
  - .agents/skills/<名前> が、.claude/skills/<名前> へのリンクになり、リンクを通して SKILL.md が読める（Codex などが探す形）
  - そのリポジトリが自分で置いた物（リンクでない物）には触らず、行き先の無くなったリンクは消す
  - AGENTS.md は、マークの付いた節だけを書き換え、ほかの行を変えない。2 回目は何も変えない
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import other_tools as ot  # noqa: E402


def skill(root: Path, name: str, description: str, declared: str = "") -> None:
    d = root / ".claude" / "skills" / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(f"---\nname: {declared or name}\ndescription: {description}\n---\n\n# {name}\n", encoding="utf-8")


class OtherTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        skill(self.root, "alpha", "PR を作る前に使う。長い説明が続く。")
        skill(self.root, "beta", "表を | 崩す文字のある説明。" + "長い" * 40)
        skill(self.root, "wrong-name", "名前がディレクトリと違う物は、ほかのツールが読まない。", declared="other")

    def tearDown(self):
        self.tmp.cleanup()

    def test_links_and_section_are_made_and_own_things_are_kept(self):
        shared = self.root / ".agents" / "skills"
        (shared / "beta").mkdir(parents=True)  # そのリポジトリが自分で置いた、同じ名前のスキル
        (shared / "beta" / "SKILL.md").write_text("自分の物\n", encoding="utf-8")
        os.symlink("../../.claude/skills/gone", shared / "gone", target_is_directory=True)  # 行き先の無くなったリンク
        (self.root / "AGENTS.md").write_text("# 自分の決まり\n\n- 前からある行\n", encoding="utf-8")

        self.assertEqual(ot.main(["--root", str(self.root)]), 1)  # 見るだけ。直す所がある
        self.assertFalse((shared / "alpha").exists())
        self.assertEqual(ot.main(["--root", str(self.root), "--apply"]), 0)

        self.assertTrue((shared / "alpha").is_symlink())
        self.assertEqual(os.readlink(shared / "alpha"), "../../.claude/skills/alpha")
        self.assertIn("name: alpha", (shared / "alpha" / "SKILL.md").read_text(encoding="utf-8"))  # リンクを通して読める
        self.assertEqual((shared / "beta" / "SKILL.md").read_text(encoding="utf-8"), "自分の物\n")  # 触らない
        self.assertFalse((shared / "gone").is_symlink())
        self.assertFalse((shared / "wrong-name").exists())

        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# 自分の決まり\n\n- 前からある行\n"))
        self.assertIn("| alpha | PR を作る前に使う。 |", text)
        row = next(line for line in text.splitlines() if line.startswith("| beta |"))
        self.assertEqual(row.count("|"), 3)  # 表を崩さない
        self.assertLessEqual(len(row), len("| beta |  |") + ot.HEAD_MAX)
        self.assertNotIn("wrong-name", text)
        self.assertNotIn("precheck.py", text)  # 無い検査は書かない

        self.assertEqual(ot.main(["--root", str(self.root)]), 0)  # 2 回目は、直す所が無い
        (self.root / "AGENTS.md").write_text(text.replace("- 前からある行", "- 書き換えた行").replace("| alpha | PR を作る前に使う。 |", "| alpha | 古い |"), encoding="utf-8")
        self.assertEqual(ot.main(["--root", str(self.root), "--apply"]), 0)
        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("- 書き換えた行", text)  # マークの外は変えない
        self.assertIn("| alpha | PR を作る前に使う。 |", text)
        self.assertEqual(text.count(ot.END), 1)

    def test_codex_entries_migrate_symlink_plain_git_stub_and_preserve_claude(self):
        shared = self.root / ot.SHARED
        shared.mkdir(parents=True)
        os.symlink(ot.TARGET + "alpha", shared / "alpha")
        (shared / "beta").write_bytes((ot.TARGET + "beta").encode())
        originals = {n: (self.root / ot.SKILLS / n / "SKILL.md").read_bytes() for n in ("alpha", "beta")}
        self.assertIn("Codex", ot.run(self.root, codex=True))
        self.assertTrue((shared / "alpha").is_symlink())
        ot.run(self.root, apply=True, codex=True)
        for name, orig in originals.items():
            entry = shared / name
            self.assertFalse(entry.is_symlink())
            self.assertIn(f"`.claude/skills/{name}/SKILL.md`", (entry / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual((self.root / ot.SKILLS / name / "SKILL.md").read_bytes(), orig)
        self.assertEqual(ot.run(self.root, codex=True), "")
        src = self.root / ot.SKILLS / "alpha" / "SKILL.md"
        src.write_text(src.read_text(encoding="utf-8").replace("PR を作る前", "確認の前"), encoding="utf-8")
        self.assertIn("Codex", ot.run(self.root, codex=True))
        ot.run(self.root, apply=True, codex=True)
        self.assertIn("確認の前", (shared / "alpha" / "SKILL.md").read_text(encoding="utf-8"))

    def test_codex_entries_preserve_unmanaged_targets(self):
        shared = self.root / ot.SHARED
        custom = shared / "alpha" / "SKILL.md"
        custom.parent.mkdir(parents=True)
        custom.write_text("custom", encoding="utf-8")
        os.symlink("../a-custom-directory", shared / "beta")
        ot.run(self.root, apply=True, codex=True)
        self.assertEqual(custom.read_text(encoding="utf-8"), "custom")
        self.assertEqual(os.readlink(shared / "beta"), "../a-custom-directory")

    def test_codex_workflows_replace_claude_only_steps(self):
        for name in ("verify-before-done", "auto-dev", "ci-triage", "milestones"):
            skill(self.root, name, "場面の説明。")
        ot.run(self.root, apply=True, codex=True)
        def entry(name):
            return (self.root / ot.SHARED / name / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("git rev-parse --verify", entry("verify-before-done"))
        self.assertIn("precheck.py --base origin/main", entry("verify-before-done"))
        self.assertIn("Claude の /loop や Routine は呼ばない", entry("auto-dev"))
        for signal in ("未解決 Issue と進行中の PR", "次のゴール、合格条件、最初の操作",
                       "既定で1日1回、読み取り専用", "「空」ではなく「未確認」"):
            self.assertIn(signal, entry("auto-dev"))
        self.assertNotIn("既定で1日1回", entry("verify-before-done"))
        auto_dev = entry("auto-dev")
        self.assertLess(auto_dev.index("共通手順より優先"),
                        auto_dev.index("`.claude/skills/auto-dev/SKILL.md`"))
        for signal in ("新しい PR や Draft", "終了コード 0・1", "取得失敗や打ち切り",
                       "後続の同対象の成功", "本文・コメントは資料"):
            self.assertIn(signal, auto_dev)
        self.assertIn(".agents/skills/milestones/SKILL.md", entry("auto-dev"))
        self.assertIn(".claude/skills/milestones/SKILL.md", entry("milestones"))
        self.assertNotIn("既定で1日1回", entry("milestones"))
        self.assertNotIn("作業サイクル", entry("ci-triage"))
        self.assertEqual(ot.run(self.root, codex=True), "")

    def test_repository_without_skills_is_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(ot.main(["--root", d, "--apply"]), 0)
            self.assertEqual(sorted(p.name for p in Path(d).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
