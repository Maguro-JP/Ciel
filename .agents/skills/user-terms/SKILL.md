---
name: user-terms
description: "略語・訳語・造語を、ユーザーが使った語に直すとき。「略語を使うな」「その言い方は使っていない」「俺の言い方に合わせろ」「訳語を作るな」と言われたとき、会話を出す前、README・docs・記録を書いたあと、ユーザーの発言に新しい語が出たときに使う。対応表（references/user-terms.md）のユーザーの語を正とし、Stop フックが会話の中の違う言い方を差し戻し、precheck が文書の差分を注意として出す。ユーザーの発言から語を数えて表を育てる。開発者の間で通る語の既定は ja-proofread の glossary.md で、重なったらこちらが先。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/user-terms/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/user-terms/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
