---
name: workspace-policy
description: "リポジトリでの作業の進め方を一度だけ決めて記録するとき。そのリポジトリで初めて PR を作る前、初めて CI を見る前、「設定して」「毎回聞かれるのを止めたい」と言われたとき、既存の記録が古くなったときに使う。自動マージの可否、同時に開いてよい PR の本数、人のレビューが要るかを決め、.claude/policy/<ユーザー名>.json に記録する。リポジトリの規約が人の関与を求めている場合は自動マージを選ばせない。個々の PR をマージする判断そのものは solo-pr-flow が行う。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/workspace-policy/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/workspace-policy/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
