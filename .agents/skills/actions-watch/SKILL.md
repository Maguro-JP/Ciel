---
name: actions-watch
description: "GitHub Actions の通知を必ず受け取り、終わる前に確認を出さず、終わったら必ず結果を書くためのもの。PR を作った直後、PR のブランチに push した直後、Actions の通知（check_suite、workflow_run）を受けたとき、「通知を受け取れ」「Actions を見て」「終わってないのに聞くな」「終わったのに見てない」と言われたときに使う。PR を作ったら subscribe_pr_activity で購読し、完了の通知が来るまでマージせず、来たら、通ったら ✅、落ちたら ❌ で結果を 1 行書いて、通ったら聞かずにマージ（方針で人のレビューが要るときだけ PR の番号と結果を添えてマージの ❓）、落ちたら ci-triage に進む。Stop フックと PreToolUse フックが順番を止め、UserPromptSubmit フックが通知のターンに何をするかを差し込む。落ちた原因の特定は ci-triage、PR の作り方とマージの手順は solo-pr-flow。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/actions-watch/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/actions-watch/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
