---
name: handoff-talk
description: "AI どうしが、リポジトリを通して引き継ぎと会話をするためのもの。「引き継いで」「引き継ぎを書いて」「前のセッションの続き」「ほかのセッションに伝えて」「聞いて」「連絡して」「連絡を見て」と言われたとき、セッションの始めに引き継ぎや連絡が差し込まれたとき、作業の区切りと終わり、main に入っていない作業のブランチが残っていると知らされたときに使う。専用のブランチ claude/handoff-talk に、引き継ぎと連絡を 1 件 1 ファイルで読み書きし、作業の木には触らない。スキルの要請は skill-request、作業の控えは auto-dev の checkpoint.py。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/handoff-talk/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/handoff-talk/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
