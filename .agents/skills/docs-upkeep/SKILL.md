---
name: docs-upkeep
description: "README と docs とスキルの文を、今のリポジトリに合わせて最新に保つとき。スキル・フック・スクリプトを足した・消した・名前を変えたあと、README や docs を書いたあと、PR を出す前（validate と precheck が動かす）、「README が古い」「リンクが切れている」「整理して」「最新化して」と言われたときに使う。壊れたリンク、無いファイルへの言及、スキル一覧の抜けと余り、辿れない文書を誤りとして止め、古くなる数字、予定の語、重複した段落、強調の記号を注意として出す。日本語の言い回しは ja-proofread、中身の精査は content-audit。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/docs-upkeep/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/docs-upkeep/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
