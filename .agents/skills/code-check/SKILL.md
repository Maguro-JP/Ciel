---
name: code-check
description: "作った物のバグやクラッシュ・不具合や脆弱性・情報の扱いや漏洩を、実績のあるツールで機械で確認するとき。「ちゃんと確認して」「バグが無いか見て」「クラッシュする」「脆弱性は?」「情報が漏れてないか」「問題が多発してる」「便利なツールを使え」と言われたとき、コードを書いたあと、完了と言う前、PR の前、公開の前、月に 1 回の整理整頓で使う。ruff・bandit・semgrep・shellcheck・detect-secrets・gitleaks・pip-audit・npm audit・eslint・tsc・pytest を先に入れて使い（tools.py --install）、無い物だけ自分の正規表現で補う。書き込みのたびにフックが重大を差し込み、precheck が重大で止め、repo-management の段で表にする。依存の CVE の週 1 回の見張りは vuln-watch、鍵の型は secret-leak-check、非公開の名前や費用は content-audit、UI は ui-design。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/code-check/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/code-check/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
