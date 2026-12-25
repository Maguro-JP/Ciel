---
name: skill-audit
description: "既存の Claude スキル（SKILL.md）を診断・改善するとき。「このスキルが発動しない」「description を直したい」「スキルが長すぎる」「スキルをレビューして」「誤爆する」といった相談や、skills/ 配下のファイルの改善依頼で使う。ゼロから新規スキルを作る場合は skill-creator を使い、通常のコードレビューには使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/skill-audit/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/skill-audit/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
