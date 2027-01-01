---
name: skill-request
description: "どのセッションからでも Ciel にスキルを要請し、Ciel がそれを受けて作る・直す・配るためのもの。作業中に「こういうスキルが欲しい」「このスキルが足りない」「毎回同じ手順を組み立てている」と気づいたとき、ユーザーに「スキルにして」「Ciel に頼んで」「要請を出して」と言われたとき、Ciel のセッションで「要請を見て」「要請に対応して」と言われたとき、週 1 回の skill-upkeep の観察で使う。要請はそのリポジトリの docs/reports/skill-requests.md に 1 件 1 節で書き、その作業の PR に入れる。Ciel は手元の clone から集めて作り、PR とマージのあとに配り、状態を書き戻す。スキルを作る手順そのものは skill-upkeep の新作、1 つのスキルの診断は skill-audit。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/skill-request/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/skill-request/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
