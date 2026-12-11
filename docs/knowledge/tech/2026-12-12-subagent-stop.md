# エージェントの終わりにも検査を掛ける（報告は SubagentHandback で届き、SubagentStop には入らない）

- 日付: 2026-12-12
- 語: SubagentStop,SubagentHandback,エージェント,担当,agent_transcript_path,stop_hook_active,PreToolUse,報告,設定の読み直し

## 情報
- 公式の文書（https://code.claude.com/docs/en/hooks 。2026-12-12 に読んだ）: SubagentStop は、エージェントが答え終えたときに動く。入力は、共通の項目のほかに `stop_hook_active`、`agent_id`、`agent_type`、`agent_transcript_path`、`last_assistant_message`。`transcript_path` は親のセッションの記録で、`agent_transcript_path` がエージェントの記録（`subagents/` の中）
- 同じ文書: 終了コード 2 は「エージェントが止まるのを止める」。標準エラーの文は、`decision: "block"` の `reason` と同じ道でエージェントに届く。matcher はエージェントの種類（`agent_type`。SubagentStart と同じ値）で絞れる
- 同じ文書: Claude Code 2.1.271 から、SubagentHandback のツールを持つエージェントは、報告をそのツールで渡してから止まる。`last_assistant_message` に入るのは終わりの文で、報告ではない。報告は、SubagentHandback の PreToolUse か PostToolUse の `tool_input.message` で読む
- 同じ文書: SubagentHandback の呼び出しを止めると、Claude Code は、報告が届いていないことと、もう一度呼ぶことを、3 回までエージェントに伝える。止め続けると、エージェントは報告を渡さずに終わる
- 同じ文書: 入力の候補を作るなどの、Claude Code の中のエージェントの終わりにも SubagentStop が動く。そのときの `agent_type` は、セッションが `--agent` を使っていなければ空。種類を名指しした matcher は、空の `agent_type` に合わない
- 公式の文書（https://code.claude.com/docs/en/tools-reference 。2026-12-12）: SubagentHandback は、自動のモードで、Agent ツールが手元で動かすエージェント（フォークを除く）にだけ渡される
- 公式の文書（https://code.claude.com/docs/en/settings 「When edits take effect」。2026-12-12）: Claude Code は設定のファイルを見張り、変わると読み直す。`permissions` と `hooks` の変更は、動いているセッションに、開き直さずに効く。途中で作った設定のファイルも読む。開き直さないと効かないのは `model` や `effortLevel` など
- 入っている版は Claude Code 2.1.345（`claude --version`。2026-12-12）
- 動かして確かめた（2.1.345 の本物の記録 67 本。2026-12-12）: エージェントの記録は `<親の記録の名前>/subagents/agent-<agentId>.jsonl` にあり、どの行も `isSidechain` が真になっている。最初の行（文字列の user）が親の渡した仕事で、途中で届く親の文は、`origin.kind` が `coordinator`、`isMeta` が真の行として入る。Edit と Write の結果の行には、`toolUseResult`（書く前の中身）が付かない。SubagentHandback の結果は `{"success":true,"message":"Report delivered to your caller."}` と返る
- 動かして確かめた（同じ記録）: 裏で動かしたエージェントの報告は、親の記録に、`origin.kind` が `peer` の user の行（`[Subagent hand-back]` で始まる文字列）として届く。Agent ツールの結果（tool_result）は「Async agent launched successfully」で、報告ではない
- 動かして確かめた（同じ記録）: PreToolUse のフックが終了コード 2 で止めた呼び出しの結果は、`is_error` が真で、文が `PreToolUse:<ツール> hook error:` で始まる
- 確かめていない: 登録した SubagentStop と、SubagentHandback の PreToolUse のフックが、動いているセッションで実際に動くところ（登録は親がする）。PreToolUse の入力に `agent_transcript_path` が入るか（文書に無いので、`transcript_path` と `agent_id` から組み立てる）。SubagentHandback を終了コード 2 で止めたときに、文書の「deny を返す」と同じ扱いになるか

## 知識
Stop フックは、親のセッションの終わりにしか動かない。作業をエージェントに出すと、エージェントの報告はどの検査も通らずに親へ届く。報告は主張で、根拠ではない。親がそれを根拠にして完了を書くと、根拠の無い完了が、エージェントを通るだけで通る。

エージェントの終わりは 2 つの形で来る。自動のモードでは、報告は SubagentHandback の呼び出しで渡され、SubagentStop の `last_assistant_message` には入らない。SubagentStop だけに掛けた検査は、空の文を見て通す。報告を見るには、SubagentHandback の PreToolUse にも掛ける。

差し戻しは 1 回にする。SubagentStop は `stop_hook_active` で見分けられる。SubagentHandback には同じ項目が無いので、エージェントの記録の、すぐ前の SubagentHandback の結果で見分ける（止められていれば、出し直し）。3 回止め続けると報告が届かなくなるので、数え間違えても通す側に倒す。

エージェントの記録の形は、親の記録と違う。`isSidechain` の行を飛ばす読み方では、全部の行を飛ばして、何も見ずに通す。書く前の中身が無いので、編集の検査は、置き換えの前の文（ファイルの一部）だけで決めることになり、行や名前の途中で切れた文を「消した」と数えやすい。

設定のファイルの `hooks` の変更は、開いているセッションにも効く。登録が変わったことを知らせる仕組みは要らない。届かないのは、作業のブランチに無いファイル（デフォルトのブランチを取り込んでいない）の方。

使えない場合と限界: 完了の語と出力の照合は、エージェントの記録の全部の出力を相手にする。Read・Grep と、ファイルを見るだけの Bash で読んだソースの中の文（「successfully merged」を含むテスト）は、根拠から外した。動かすコマンドと並んだ出力（`git pull` の Fast-forward、スクリプトや `git log` が出した文）は、結果と見分けられないので、今も根拠に数える。本物の記録 68 本に根拠の無いマージの主張を当てると、外す前は 11 本で、外したあとは 7 本で通った。入力の候補を作るエージェントは `agent_type` が空なので見ない。`--agent` を使うセッションでは見分けられない。

## アルゴリズム
入力は、フックの入力（JSON）。出力は 3 通りある。見るときは、エージェントの記録のパスと報告の文の組を返す。見ずに通すときと、エージェントの終わりではないときは、それぞれを表す値を返す。
1. `hook_event_name` が SubagentStop でも PreToolUse でもなければ、エージェントの終わりではない（Stop として、今までどおりに見る）
2. エージェントの記録のパスを決める。`agent_transcript_path` があればそれ。無ければ、`transcript_path` の `.jsonl` を外した名前に `subagents/agent-<agent_id>.jsonl` を足す。ファイルが無ければ、見ずに通す
3. 記録のツール呼び出しを順に読み、結果があるか・結果が失敗かを付ける
4. SubagentStop: `stop_hook_active` が真、`agent_type` が空、最後の呼び出しが SubagentHandback（報告は 5 で見ている）のどれかなら、見ずに通す。そうでなければ、報告は `last_assistant_message`
5. PreToolUse: `tool_name` が SubagentHandback でなければ、見ずに通す。結果のある SubagentHandback のうち最後の物が失敗なら、出し直しなので、見ずに通す。そうでなければ、報告は `tool_input.message`
6. 各フックは、報告の文を、エージェントの記録の全部（人の発言で区切らない）と突き合わせ、当たれば標準エラーに 1 行を出して 2 で終える

端の場合: 記録が無い、報告が空、入力が JSON でない、部品（agent_report.py）が無い配り方は、どれも見ずに通す。親の記録を、エージェントの記録として読まない。
費用: エージェントの記録（数 MB まで）を 1 回読む。本物の記録で、1 本のフックが 0.5 秒より短い。ネットワークは使わない。

## 技術
- 場所: `.claude/skills/verify-before-done/hooks/agent_report.py`（見分け）、`.claude/skills/verify-before-done/hooks/done_check.py`（完了の語と出力）、`.claude/skills/no-fake/hooks/fake_gate.py`（編集の中身）、`.claude/skills/common-sense/hooks/guess_gate.py`（推測の語）、`.claude/skills/common-sense/hooks/_cs.py`（エージェントの記録の読み方）
- テスト: `.claude/skills/verify-before-done/scripts/test_done_check.py`、`.claude/skills/no-fake/scripts/test_hooks.py`、`.claude/skills/common-sense/scripts/test_gates.py`

## 実装
done_check.py、fake_gate.py、guess_gate.py の 3 本が、エージェントの終わりの入力を読めるようにした。親の側の done_check.py は、Agent の結果と届いた報告を、ツールの出力に数えない。報告が届いたあとの完了の語は、届いたあとの自分の出力と照合する。
本物のエージェントの記録を入力にして、3 本を手で動かした出力（2026-12-12。報告は、その記録の最後の SubagentHandback の文）:

```
記録 67 本
  ('handback', 'done_check.py', 0) 60
  ('handback', 'fake_gate.py', 0) 59
  ('handback', 'fake_gate.py', 2) 1
  ('handback', 'guess_gate.py', 0) 60
  ('stop', 'done_check.py', 0) 67
  ('stop', 'fake_gate.py', 0) 67
  ('stop', 'guess_gate.py', 0) 67
根拠の無いマージの主張を当てた結果（終了コードごと）: {2: 56, 0: 11}
```

fake_gate.py が差し戻した 1 本は、テストの関数を 2 つ別の名前のテストに置き換えたエージェントで、報告に「🟡 弱めた:」の行が無かった（当たり）。
最初に流したときは、もう 1 本も「テストを消した」と差し戻した。置き換えの前の文が、名前の途中で切れていて、今のファイルの名前と合わなかった
（書く前の中身が、エージェントの記録に無いため）。偽の当たりなので、名前の頭が今のファイルに残っていれば数えない形に直してから、流し直した。
