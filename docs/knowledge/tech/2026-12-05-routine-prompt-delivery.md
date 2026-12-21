# ルーティンの文は、通知を読むツールの結果として届く（古い決まりのままの文に、今の決まりを差し込む）

- 日付: 2026-12-05
- 語: ルーティン, 予約の起動, trigger_fire, ReadNotifications, PostToolUse, UserPromptSubmit, matcher, additionalContext, update_trigger, long-dev, 古い決まり

## 情報
- 動かして確かめた（会話の記録の実物。2026-11-14 から 2026-12-04 の ReadNotifications の結果 49 件）: 予約の起動（ルーティンと 1 回きりの予約）の 5 件は、すべて通知として届いた。一言として届いた物は 0 件
- 同じ記録: 先に、`<task-notification>` の中に `queued-remote-notifications` と `scheduled trigger (the stored prompt of a routine or task on this account)` と書かれた知らせが届く。UserPromptSubmit のフックはここで動くが、この一言にルーティンの文は入っていない。文は、そのあとの ReadNotifications の結果に入る
- 同じ記録: 結果の形は `{"notifications": [{"notification_id", "origin", "queued_at", "content", "arrived_at"}], "remaining", "read_at"}`。origin は、予約の起動が `trigger_fire`、GitHub の通知が `github_webhook`。本文の終わりに `<system-reminder>This task fired at … Fired by routine …</system-reminder>` の 1 行が足される。文の形（tool_result）では、本文ごとに `--- Notification N of M · … · origin: scheduled trigger (…) · … ---` の見出しが付く
- 公式の文書（https://code.claude.com/docs/en/hooks 、2026-12-05 に読んだ）: matcher は、英数字・`_`・`-`・空白・`,`・`|` だけなら名前の完全一致（`|` と `,` で並べられる）。ほかの文字があれば、端を固定しない正規表現。`Read|Edit` は `ReadNotifications` に当たらない
- 同じ文書: `hookSpecificOutput.additionalContext` は、UserPromptSubmit では一言の横に、PostToolUse ではツールの結果の横に入る。PostToolUse の入力には `tool_name`、`tool_input`、`tool_response`、`tool_use_id` がある
- 見ていない: PostToolUse のフックに渡る ReadNotifications の `tool_response` の実物と、このツールで PostToolUse のフックが動くこと（それまでの登録に、この名前に当たる matcher が無かった）。記録の結果と同じ形として作り、文の形と JSON の文字列の形も受けるようにした
- 試していない: ルーティンの文を、そのルーティンが書き込む会話の外から `update_trigger` で直せるか。直せない前提で、文が届く会話の側に知らせる形にした

## 知識
ルーティンの文は、保存したときの決まりのまま届く。CLAUDE.md・スキル・フックを直しても、文の中の決まりは変わらない。
文は起きるたびに届くので、その会話は、文に書かれた古い決まりのとおりに動く（毎回マージの前に確認を出す、など）。
配る側（スキルの置き場）からできるのは、届いた文を読むフックを配り、今の決まりと、文を直す手順を知らせること。

クラウドのセッションでは、予約の起動の文は UserPromptSubmit の入力（`prompt`）に入らない。通知を読むツールの結果に入るので、
文を見るフックは PostToolUse（matcher は `ReadNotifications`）に登録する。UserPromptSubmit だけに登録すると、1 回も当たらない。
通知の結果には GitHub の通知の本文も混ざる。PR の本文や差分に同じ語が引かれていることがあるので、origin が予約の起動の本文だけを見る。

使えない場合と限界:
- 人が打った一言とルーティンの文は、文だけでは完全に見分けられない（「<owner/repo> で auto-dev … を実行する」は、人の一言と同じ形）。一言として届いた文は、ひな形の出だしがあるときだけ見て、人の一言には言い返さない。ユーザーの今の一言が一番上
- 無いことで当てる項目（エージェントの指示が無い）は、今のひな形にその指示が入っていないと、今のひな形にも当たる。フックの表とひな形は、同じテストで突き合わせる
- ルーティンごとに決まりが違う（PR とマージの前に聞くと決めた見回りがある）。見る文は、決まりを知っているルーティン（long-dev、auto-dev）に限る

## アルゴリズム
入力はフックの入力（JSON）。出力は、差し込む文（当たらなければ何も出さない）。
1. `tool_name` があれば PostToolUse。名前の終わりが `ReadNotifications` でなければ終える。`tool_response` から本文を取り出す。dict なら `notifications[]` のうち origin が予約の起動の `content`。文なら見出しで切り、見出しに `scheduled trigger` のある本文。JSON の文字列なら、解いてから同じ
2. `tool_name` が無ければ UserPromptSubmit。入力の `prompt` が、差し戻し・通知の知らせ・エージェントの報告・要約・子への依頼文なら終える。ひな形の出だし（「の long-dev。」、番号の付いた「開発: … auto-dev」）か、予約の起動で付く行があるときだけ、候補にする
3. 候補ごとに、終わりに足された 1 行（system-reminder）を外す。long-dev か auto-dev の語が無ければ飛ばす
4. 文を「。」と改行で切り、表の項目ごとに、古い形に当たる文があるかを見る。項目に「当てない文」の形があれば、その形のある文は飛ばす（方針で人の返事が要るときだけ聞く、は今の決まり）
5. ひな形の出だしがあるのに、エージェントの語（エージェント、Agent、agents.py）が無ければ、エージェントの項目を足す
6. 当たった項目が 1 つでもあれば、出だしの 1 文、項目ごとの今の決まり、文を直す手順の 1 文を改行でつなぎ、`additionalContext` に出す。イベントの名前は 1 か 2 で決めた物
端の場合: 壊れた入力、空の入力、`tool_response` が無い入力では、何も出さずに 0 で終える。通知が複数あれば、当たった項目をまとめて 1 回だけ出す。
費用: 文の長さに比例する正規表現の照合を、表の形の数だけ行う。差し込みは 1 回 400 文字まで。

## 技術
- 場所: `.claude/skills/long-dev/hooks/stale_routine.py` の `fired_bodies`（通知の結果から、予約の起動の本文を取り出す）、`candidates`、`stale_items`、表の `RULES`
- 場所: `.claude/settings.json` と `.claude/skills/repo-bootstrap/templates/settings.json` の、UserPromptSubmit と PostToolUse（matcher は `ReadNotifications`）の登録
- テスト: `.claude/skills/long-dev/scripts/test_stale_routine.py`

## 実装
- long-dev のルーティンの文に残った古い決まり（PR とマージの前の確認、白いマークの 4 種類、エージェントの指示が無い）に、今の決まりを差し込むフックとして入れた
- テストの出力: `Ran 12 tests in 1.211s`、`OK`
- 記録の実物の通知 49 件を、dict と文の両方の形で通した出力: 終了コードは全部 0、差し込みは 0 件（古い long-dev の文は、この記録には無い）
- 実物の入れ物（見出し、前書き、終わりの 1 行）の本文だけを古い long-dev の文に差し替えた 5 件: dict でも文でも `exit=0 event=PostToolUse 長さ=400`。GitHub の通知が 6 件混ざった回でも同じ
- 3 項目とも当たったときの差し込み（400 文字）の出だし: `このルーティンの文には古い決まりが残っている。今の決まり（CLAUDE.md の「ユーザーの決めたこと」）に従う。`
