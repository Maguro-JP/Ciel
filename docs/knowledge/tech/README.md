# 調べ物から作った知識と技術

調べ物を 情報 → 知識 → アルゴリズム → 技術 → 実装 の段で残した一覧。`knowledge.py --index` が書き直す。手で直さない。
調べる前に `knowledge.py --find <語>` でここを探す。

| 題 | 段 | 技術の場所 | 日付 |
|---|---|---|---|
| [スキルが呼ばれない原因（一覧の枠、名前だけの知らせ、まとめ直し）と、場面で呼ばせるフック](2026-12-26-skills-not-invoked.md) | 実装 | `.claude/skills/skill-master/hooks/teach.py` | 2026-12-26 |
| [複数の AI や人が同時に作業しても、互いの作業を壊さない（見えない相手を見えるようにし、相手の物があるときだけ止める）](2026-12-13-note-53256973.md) | 実装 | `.claude/skills/work-together/scripts/wtlib.py` | 2026-12-13 |
| [エージェントの消費は「往復の数 × 文脈の大きさ」で増える（記録から測って、フックで予算を掛ける）](2026-12-12-agent-budget.md) | 実装 | `.claude/skills/token-efficiency/scripts/agent_cost.py` | 2026-12-12 |
| [AI どうしの引き継ぎと連絡は、専用のブランチに 1 通 1 ファイルで置き、作業の木に触らずに読み書きする](2026-12-12-handoff-talk.md) | 実装 | `.claude/skills/handoff-talk/scripts/htstore.py` | 2026-12-12 |
| [帳簿のバグを REST で Issue に残し、二重に作らず、失敗を作ったように見せない](2026-12-12-rest-issue.md) | 実装 | `.claude/skills/auto-dev/scripts/issues.py` | 2026-12-12 |
| [スキルを、Claude Code のほかの AI のツールでも使えるようにする（.agents/skills のリンクと AGENTS.md の節）](2026-12-12-skills-for-other-tools.md) | 実装 | `.claude/skills/skill-sync/scripts/other_tools.py` | 2026-12-12 |
| [古い決まりのルーティンの文を機械で直し、直すまで Stop で差し戻す（PostToolUse の入力の形と、フックが動いた跡）](2026-12-12-stop-posttooluse.md) | 実装 | `.claude/skills/long-dev/scripts/routine_fix.py` | 2026-12-12 |
| [エージェントの終わりにも検査を掛ける（報告は SubagentHandback で届き、SubagentStop には入らない）](2026-12-12-subagent-stop.md) | 実装 | `.claude/skills/verify-before-done/hooks/agent_report.py` | 2026-12-12 |
| [CI の lint を手元で同じ引数で流し、分かれ目から増えた指摘だけで落とす](2026-12-05-ci-lint.md) | 実装 | `.claude/skills/verify-before-done/scripts/ci_lint.py` | 2026-12-05 |
| [open の Issue は REST の一覧で読み、読んだ記録との差で手の要る物だけを出す](2026-12-05-open-issue-rest.md) | 実装 | `.claude/skills/auto-dev/scripts/issues.py` | 2026-12-05 |
| [ルーティンの文は、通知を読むツールの結果として届く（古い決まりのままの文に、今の決まりを差し込む）](2026-12-05-routine-prompt-delivery.md) | 実装 | `.claude/skills/long-dev/hooks/stale_routine.py` | 2026-12-05 |
| [Stop フックの入力を読む（再入の見分けと、大きい入力）](2026-12-05-stop.md) | 実装 | `.claude/hooks/lang-check.sh` | 2026-12-05 |
| [致命的なバグの修正版を出す手順と、バグの帳簿（クラッシュの出力は失敗した実行に出る）](2026-11-21-bug-first-hotfix.md) | 実装 | `.claude/skills/bug-first/scripts/bugs.py` | 2026-11-21 |
| [見せかけの実装とテストを機械で拾う（足した行だけを見て、ターンの終わりに差し戻す）](2026-11-21-no-fake-shapes.md) | 実装 | `.claude/skills/no-fake/scripts/fake_scan.py` | 2026-11-21 |
| [推測と古い知識をフックで止める（失敗は PostToolUse に来ない）](2026-11-15-common-sense-hooks.md) | 実装 | `.claude/skills/common-sense/hooks/_cs.py` | 2026-11-15 |
| [フックの登録は、作業ディレクトリに頼らない](2026-11-14-hook-working-directory.md) | 実装 | `.claude/hooks/run.sh` | 2026-11-14 |
| [調べ物を 5 段で残し、段を節の中身から数える](2026-11-14-research-ladder.md) | 実装 | `.claude/skills/research-to-tech/scripts/knowledge.py` | 2026-11-14 |
| [独立した作業を子のセッションに分け、難易度でモデルを選ぶ](2026-11-14-session-fanout.md) | 実装 | `.claude/skills/feedback-session/scripts/fanout.py` | 2026-11-14 |
| [GitHub Actions の通知を会話の記録から読む](2026-11-09-actions-webhook.md) | 実装 | `.claude/skills/actions-watch/scripts/ci_state.py` | 2026-11-09 |
| [魅せる README の節の順と、根拠の決まり](2026-11-07-readme-structure.md) | 実装 | `.claude/skills/readme-showcase/scripts/readme_check.py` | 2026-11-07 |
| [検査は実績のあるツールを先に使い、同じ行の検出を 1 つに畳む](2026-11-07-security-scanners.md) | 実装 | `.claude/skills/code-check/scripts/tools.py` | 2026-11-07 |
