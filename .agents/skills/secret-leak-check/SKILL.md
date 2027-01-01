---
name: secret-leak-check
description: "機密情報が漏れていないか調べるとき。「秘密情報が入ってないか確認して」「APIキーが漏れてない?」「公開前にチェックして」「このリポジトリを public にしても大丈夫か」「.env をコミットしてしまった」「鍵を push した」といった依頼や、リポジトリの公開・PR のマージ・リリースの前に使う。検出した鍵は必ずローテートを先に案内する。通常のコードレビューや脆弱性診断、依存関係の CVE 調査には使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/secret-leak-check/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/secret-leak-check/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
