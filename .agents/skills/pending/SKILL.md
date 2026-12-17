---
name: pending
description: "自律開発が脇に置いた判断待ち（docs/reports/pending.md）を、リポジトリを横断して見る・答えるとき。「判断待ちは?」「何を決めればいい?」「決めてほしいことある?」「判断待ち 6 は A で」「答えを入れて」と言われたとき、日報や patrol で答え待ちの件数を見たときに使う。答えの無い項目だけを一覧にし、答えは pending.md に書いて PR でマージし、紐づけ先のセッションに知らせる。項目を新しく作る側（auto-dev が脇に置くとき）には使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/pending/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/pending/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
