---
name: background-first
description: "長い処理を裏で動かし、ターンを短く終えて、ユーザーの一言を先に受けるためのもの。「バックグラウンドで」「裏でやって」「実行中でも反応して」「俺が優先」「待たせるな」「並行で」と言われたとき、1 分を超えそうなコマンド（precheck、validate、テスト一式、npm や pip、clone、scan、ビルド、配布）を呼ぶとき、3 手以上の調べものや検査を始めるとき、1 時間を超える作業を始めるときに使う。Bash は run_in_background で出力をファイルに、多段の作業は Agent（run_in_background）か子のセッションに出し、親は 🔵 1 行でターンを終える。待つのに sleep や polling をしない。フックが前面の長いコマンドを止め、長いターンを知らせる。トークンの節約は token-efficiency、子のセッションの設定は feedback-session。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/background-first/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/background-first/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
