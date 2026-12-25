---
name: vuln-watch
description: "脆弱性を見張るとき。「脆弱性を調べて」「CVE が出た」「依存は安全か」「更新が遅れていないか」「セキュリティのニュースを見て」と言われたとき、週 1 回のルーティンで実行されたとき、依存を足した・版を上げたあと、公開の前に使う。手元の全リポジトリの依存とツールを棚卸しし、OSV と CISA の悪用済み一覧と JVN のニュースに突き合わせ、新しく出たものを周知し、直す版のある物は更新の PR を用意する。鍵の混入は secret-leak-check、自分のコードの穴は security-review、中身の精査は content-audit。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/vuln-watch/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/vuln-watch/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
