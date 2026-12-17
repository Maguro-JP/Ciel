---
name: verify-before-done
description: "「できました」「完了です」「直しました」「通りました」と報告する前に使う。コードや設定を変えたあと、本番に当てる前、PR を作る前、定期実行の仕組みを置いたあとに使う。動かした出力をそのまま貼る、本番の前に1件で試す、「予約した」と「入った」を区別する、期限つきの確認は見に行く仕組みまで入れる、の4つを守るためのもの。何も変えていない質問への回答や、調査だけで終わる作業には使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/verify-before-done/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/verify-before-done/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。

## Codex での出す前の検査

Claude の PR ゲートや Stop フックに任せず、変更したリポジトリのルートで検査する。PR の実際の base を指定し、対象の Git ref が解決できることを先に確認する。たとえば base が main のときは次のように実行する。

```bash
git rev-parse --verify 'origin/main^{commit}' && python3 .claude/skills/verify-before-done/scripts/precheck.py --base origin/main
```

base が違うときは実際の ref に替える。ref が無いときは検査済みにしない。終了コードと対象 SHA を確認し、ローカル検査、GitHub CI、実機・公開確認を分けて報告する。検査合格をマージ・公開の許可に読み替えない。
