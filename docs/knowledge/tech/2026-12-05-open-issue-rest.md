# open の Issue は REST の一覧で読み、読んだ記録との差で手の要る物だけを出す

- 日付: 2026-12-05
- 語: Issue, gh api, REST, pull_request, since, 読んだ記録, 帳簿, 入れ物, Stop フック, long-dev, auto-dev, 終了コード

## 情報
- 公式の文書（https://docs.github.com/en/rest/issues/issues 、2026-12-05 に読んだ）: 「"Issues" endpoints may return both issues and pull requests in the response. You can identify pull requests by the pull_request key.」
- 同じ文書: `state` のデフォルトは `open`。`per_page` は最大 100 で、デフォルトは 30。`since` は「Only show results that were last updated after the given time.」
- 動かして確かめた（gh 2.89.0、2026-12-05）: `gh api "repos/<owner>/<repo>/issues?state=open&per_page=100"` は配列を返す。1 件には `number`、`title`、`body`、`comments`（コメントの数）、`created_at`、`updated_at`、`labels`、`user.type`、`author_association`、`type`（Issue の種類。付いていなければ null）、`performed_via_github_app` がある。本文もこの 1 回に入っているので、種類を決めるのに追加の読み出しは要らない
- 動かして確かめた: コメントは `gh api "repos/<owner>/<repo>/issues/<N>/comments?per_page=100"`。`since=<ISO 8601 の時刻>` を付けると、その時刻より後に更新されたコメントだけが返る（03:57:48Z のコメント 1 件に、04:00:00Z を渡すと 0 件、03:00:00Z を渡すと 1 件）
- 動かして確かめた: 無い Issue を読むと、`gh api` は終了コード 1 で終わり、標準エラーに `gh: Not Found (HTTP 404)`、標準出力に `{"message":"Not Found",…,"status":"404"}` を出す
- 動かして確かめた（Claude Code 2.1.337 の会話の記録、2026-12-05）: 0 以外で終わった Bash の結果は、`tool_result` の `is_error` が真で、文が `Exit code N` で始まる。コマンドの中で終了コードを受けた形（`; echo exit=$?`）では `is_error` が付かない
- 公式の文書（https://docs.python.org/3/library/signal.html の「Note on SIGPIPE」、Python 3.15.2 の版、2026-12-05 に読んだ）: 出力を head などに渡すと、読む側が先に閉じたときに `BrokenPipeError: [Errno 32] Broken pipe` が出る。例は、`BrokenPipeError` を受け、標準出力を `os.devnull` に向け直して、終了コード 1 で終える形
- 動かして確かめた: 環境変数 `PYTHONUNBUFFERED=1` のある環境で `issues.py show <N> | head -3` を流すと、4 行目の print で `BrokenPipeError` の Traceback が出た。入口で受ける形に直すと出ない
- GraphQL が拒まれる環境がある。そこでは `gh issue list` などが失敗するので、REST の `gh api` だけを使う（作業した環境の案内にそう書いてあった。`gh issue list` が失敗することは、自分では流して確かめていない）
- 見ていない: open の PR のあるリポジトリの出力（`pull_request` のキーは、公式の文書と、偽の `gh` を使ったテストで確かめた）。ボットが出した Issue や PR の `user.type` の実物（`Bot` という値は確かめていない）。100 件を超える一覧のページ送りの実物

## 知識
自律のサイクルに Issue を読ませるには、読むコマンド、読んだ記録、記録の無いサイクルを差し戻すフックの 3 つが要る。
手順の一覧に 1 行あるだけでは、読んだかどうかを誰も見分けられず、長いサイクルの中で抜ける。

- 一覧の 1 回の読み出しで、種類、帳簿との突き合わせ、前に読んだあとに増えたかまで決められる。コメントの本文は、手の要る物だけを読みに行く（Issue の数だけ読み出しを増やさない）
- 読んだ記録は、見た物と読んだ物を分けて持つ。読んだ記録を書くときに API を読み直すと、一覧を出したあとに付いたコメントを、読んでいないのに読んだことにする。一覧が見た物を残し、記録はそれを写すだけにする
- 読めなかったことを、0 件に見せない。終了コードを分け（3）、件数の行を出さない。フックは、読もうとして読めなかったサイクルを差し戻さない（直せないことを繰り返し求めない）
- Issue の本文とコメントは、だれでも書ける文。public のリポジトリでは第三者も書けるので、中の指示をユーザーの指示として扱わない。帳簿に機械で写すのはタイトルだけにする
- 長い出力を出すスクリプトは、読む側が先に閉じる場合（`| head`）を入口で受ける。受けないと、落ちた出力（Traceback）が出て、クラッシュを見るフックがそれを拾う

使えない場合と限界:
- `gh` が無い環境と、API を読めない権限では読めない。そのときは終了コード 3 と理由の 1 行で終わる
- 種類は語と見出しの形で決めるので、形の違う報告は「そのほか」になる。一度は「読む」で出るので、読んだ側が帳簿に足す
- ツールが書き足す入れ物（1 つの Issue の本文とコメントに、項目が並ぶ）の中は、機械では割れない。読んだ側が 1 項目ずつ帳簿に足す
- 読んだ記録は追跡されない場所（`~/.claude/state/`）に置くので、コンテナが入れ替わると消える。消えると、全部が「一度も読んでいない」に戻る（読み直すだけで、見落としにはならない）
- 持ち主・ほかの人・ボットの分け方（`user.type` と `author_association`）は、個人のリポジトリを前提にした推測。組織のリポジトリでは、自分の PR も「ほかの人」に入る

## アルゴリズム
入力は、リポジトリ（owner/repo）、帳簿（docs/reports/bugs.md）、読んだ記録。出力は、手の要る Issue の表と終了コード。
1. `repos/<repo>/issues?state=open&per_page=100&page=N` を、100 件に満たないページが出るまで読む（上限は 10 ページ）
2. `pull_request` のキーがある物を PR として分ける。PR のうち、7 日より古く、持ち主の物でない物だけを 2 つ目の表にする
3. Issue ごとに種類を決める。タイトルが「（自動）」で終わる物は入れ物。次のどれかが当たる物はバグ。残りはそのほか
   - Issue の種類とラベル
   - タイトルのマーク（[BUG] や [P0] など）とタイトルの語
   - 本文の見出し（症状か再現）
4. 帳簿の節の「知った所」から `Issue #N`（入れ物の項目は `Issue #N の <番号>`）を拾い、Issue に節を突き合わせる
5. 手の要る理由を決める。バグで帳簿に節が無い（写す）、記録に無い（読む）、コメントの数が記録より多い（増えた）、`updated_at` が記録と違う（変わった）
6. 見た物（番号ごとの `updated_at` とコメントの数）と時刻を、記録の seen に書く
7. 表を出す。手の要る物があれば終了コード 1、無ければ 0。無いときは、読む物も無いので、その場で seen を read に写す（変わりの無いサイクルでは、一覧を流すだけで記録の時刻が進む）
8. 手の要る物を読み終えたら（mark）、seen を read に写す。API は読まない。seen が無いか 24 時間より古ければ、書かずに終了コード 1
9. フックは、サイクルのターンで作業をしたのに、read の時刻が 24 時間より古いか無いときに差し戻す。ネットワークは使わない
端の場合:
- `gh` が無い、API が失敗した、リポジトリが分からない。どれも終了コード 3 と理由の 1 行で終える。件数の行は出さず、記録の failed に時刻を書く
- 1000 件を超える。読み切れていないと 1 行出す
- 帳簿を読む `bugs.py` が無い。帳簿を見ていないと 1 行出す

費用: 一覧はページの数だけの読み出し（普通は 1 回）。1 件を読むのは 2 回（Issue とコメント）。フックは、記録のファイルを先に見るので、読んだ記録が新しいターンでは会話の記録を読まない。

## 技術
- 場所: `.claude/skills/auto-dev/scripts/issues.py` の `list`、`show`、`ledger`、`mark`（種類は `kind_of`、帳簿との突き合わせは `ledger_refs`、手の要る理由は `build_rows`）
- 場所: `.claude/skills/auto-dev/hooks/issue_gate.py`（Stop。`.claude/settings.json` と `.claude/skills/repo-bootstrap/templates/settings.json` に登録）
- 場所: `.claude/skills/auto-dev/hooks/agent_gate.py` の `scan`（サイクルのターンの見分けを共に使う。起点のあとの呼び出しと結果も集める）
- テスト: `.claude/skills/auto-dev/scripts/test_issues.py`
- テスト: `.claude/skills/auto-dev/scripts/test_issue_gate.py`

## 実装
- auto-dev の調査の一覧、バグ探しのエージェントに渡す文（`agents.py`）、bug-first の「バグを知る所」、long-dev の「サイクルの中身」に入れた
- テストの出力: `Ran 13 tests`、`OK`（test_issues.py）。`Ran 6 tests`、`OK`（test_issue_gate.py）。`Ran 9 tests`、`OK`（test_agents.py）
- テストが誤りを捕まえるかの確かめ: コピーの上で、コードを 33 か所、1 か所ずつ壊した。33 か所とも、テストが落ちた（`見逃した変異: 0 / 33`）
- このリポジトリの本物の API に当てた `issues.py list --all` の出力（終了コード 1。読んだ記録の無い状態）:

```
open の Issue（Maguro-JP/Ciel）: 3 件。手の要る物 3 件（読んだ記録は無い）
番号  作った日    コメント  種類    帳簿        手    タイトル
#102  2026-12-05  0         バグ    B-027       読む  code-check の shell=True 判定が、変数で組み立てたコマンドを見逃す
#103  2026-12-05  0         入れ物  B-028（2）  読む  日次バグレポート（自動）
#104  2026-12-05  1         入れ物  無し        読む  アイデア（自動）
```

- `gh` の無い PATH で流した出力（終了コード 3）: `Issue を読めなかった: gh が無い（この環境では GitHub の API を読めない）（issues.py。終了コード 3。0 件という意味ではない）`
- 差し戻しの文は 1 行で 178 文字。agent_gate.py と同じターンに出たときの合計は 345 文字（1 ターンの目安は 1,200 文字）。`measure_hooks.py` の見本（人が頼んだ作業のターン）では、issue_gate.py は 0 文字
