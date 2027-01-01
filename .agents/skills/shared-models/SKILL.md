---
name: shared-models
description: "AI の模型（LLM の .gguf、画像生成の模型、Hugging Face の模型）を取る・置く・探す・消すコードを書くとき、模型の置き場や保存先を決めるとき、インストール先やデータの置き場を決めるときに使う。「モデルの保存先」「どこに落とす」「容量が足りない」「モデルを共有」「C:\\LLM」と言われたときも使う。数 GB の模型を自作アプリどうしで共有するため、置き場を C:\\LLM の 1 か所にそろえる。アプリの設定や記録の置き場だけを決める作業には使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/shared-models/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/shared-models/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
