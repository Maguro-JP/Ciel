---
name: finish-first
description: "成果物を1つずつ完成させるとき。「完成させて」「いつ終わる?」「何か月も終わらない」「中途半端」「成果物が出てこない」と言われたとき、auto-dev や long-dev が作業を選ぶとき、成果物に関わる判断待ちで止まりそうなときに使う。完成条件を先に docs/reports/deliverables.md に書き、未完成があるうちは新しい成果物を始めず、戻せる判断はデフォルトで進め、完成は動かした出力で判定する。フックが先頭の未完成を毎ターン差し込む。完成の検証の手順は verify-before-done、判断待ちの答えは pending。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/finish-first/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/finish-first/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
