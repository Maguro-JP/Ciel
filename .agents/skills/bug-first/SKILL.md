---
name: bug-first
description: "何よりもバグ修正を優先させ、特に致命的なバグ、クラッシュや操作不能、破損や漏洩等は即修正版を出すためのもの。「バグがある」「クラッシュする」「落ちる」「固まる」「動かない」「起動しない」「壊れた」「消えた」「バグを放置するな」「修正版を出せ」と言われたとき、main のテストや Actions が落ちているとき、クラッシュの出力を見たとき、開発のサイクルの最初に使う。重さを決めて docs/reports/bugs.md に書き、致命的は今の作業を止め、再現するテストを先に書いて直し、Release まで出す。機械の確認は code-check、Actions の原因は ci-triage。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/bug-first/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/bug-first/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
