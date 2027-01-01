---
name: repo-bootstrap
description: "リポジトリに作業の土台を一度で置くとき。新しくリポジトリを作った直後、「初期設定して」「セットアップして」「このリポジトリでも同じ環境にして」「フックを入れて」と言われたとき、CLAUDE.md も .claude/ も無いリポジトリで作業を始めるときに使う。CLAUDE.md、フック入りの settings.json、検査とテストのフック、Ciel のスキル一式、最小の CI を置き、既にあるものには触らない。スキルの更新だけなら skill-sync、PR の方針を決めるのは workspace-policy を使う。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/repo-bootstrap/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/repo-bootstrap/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
