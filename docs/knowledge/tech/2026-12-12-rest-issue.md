# 帳簿のバグを REST で Issue に残し、二重に作らず、失敗を作ったように見せない

- 日付: 2026-12-12
- 語: Issue, gh api, REST, POST, 作成, ラベル, has_issues, Fixes, 閉じる語, 二重, 帳簿, 担当の期限, Stop フック

## 情報
- 公式の文書（https://docs.github.com/en/rest/issues/issues の「Create an issue」、2026-12-12 に読んだ）: 「Any user with pull access to a repository can create an issue.」「If issues are disabled in the repository, the API returns a 410 Gone status.」「Creating content too quickly using this endpoint may result in secondary rate limiting.」
- 同じ文書: `labels` は「NOTE: Only users with push access can set labels for new issues. Labels are silently dropped otherwise.」。リポジトリに無いラベルを渡したときの挙動は、書かれていない。答えの番号は 201、400、403、404、410、422（「Validation failed, or the endpoint has been spammed.」）、503
- 同じ文書の「List repository issues」: `state` は `open`・`closed`・`all`（デフォルトは `open`）。並びのデフォルトは作った日の新しい順。`per_page` は最大 100
- 公式の文書（https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api 、2026-12-12 に読んだ）: 「If you are making a large number of POST, PATCH, PUT, or DELETE requests, wait at least one second between each request.」「you should make requests serially instead of concurrently.」。止められたあとも続けると「may result in the banning of your integration」
- 公式の文書（https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue 、2026-12-12 に読んだ）: 閉じる語は close、closes、closed、fix、fixes、fixed、resolve、resolves、resolved の 9 語。「The keywords can be followed by colons or in uppercase.」。閉じるのは、デフォルトのブランチにマージしたとき（「If the pull request targets any other branch, then these keywords are ignored」）。コミットメッセージの語でも閉じる。複数の Issue は、1 件ごとに語を付ける
- 入っている版の出力（`gh api --help`、gh 2.89.0、2026-12-12）: `-f` はそのままの文字列。`-F` は true・false・null・整数を JSON の型に直し、値が `@` で始まれば、その先をファイルの名前として中身を値にする。配列は `key[]=value`。パラメータを付けると、メソッドは POST になる
- 動かして確かめた（読むだけの GET、2026-12-12）: `gh api repos/<owner>/<repo>` の答えに `has_issues` がある。`gh api repos/<owner>/<repo>/labels/bug` は、あれば `name` と `color` を返し、無いラベルでは `gh: Not Found (HTTP 404)` で終わる
- 見ていない: 本物の Issue の作成（POST）。偽の `gh` を使ったテストでだけ確かめた。`-F body=@ファイル` で読んだ中身が、型の変換（中身が整数だけのとき）を受けるかも、実物では見ていない（本文は必ず文で始まるので、当たらない）。410 と 422 の実物の出力も見ていない

## 知識
帳簿（リポジトリの中のファイル）にだけ書いたバグは、GitHub の画面からは見えにくい。帳簿の節から Issue を作り、番号を節に書いて、両方をつなぐ。
外に出す書き込みは、出したら消せない（編集の履歴と通知に残る）ので、作る前の確かめと、作れなかったときの見せ方を、作る手順の中に置く。

- 二重に作らない鍵は、タイトルに入れた帳簿の番号（`[バグ][重さ] B-NNN タイトル`）。作る前に open と closed の一覧を読み、同じ番号のタイトルがあれば、作らずにその番号を帳簿に書く。
  帳簿の番号はブランチごとに振られるので、番号は同じでタイトルの文が違う Issue には、つながず、作りもしない（つなぐと、直したときの `Fixes #N` が関係の無い Issue を閉じる）
- 同じタイトルを探すのは、一覧の読み出しで行う。検索の API は使わない（索引が遅れると、続けて流したときに二重に作る）。一覧が、作った直後の Issue をすぐに返すかは、自分では実物で確かめていない
- 一覧を読んでから作るまでの間に、ほかのセッションが同じ節の Issue を作ることがある。2 件目からは作る直前にも読み直し、作った直後にも読み直して、同じタイトルが 2 つあれば、番号の小さい方を帳簿に書いて知らせる（閉じない）
- AI には直せない件（ツールの権限が止めている書き換え）は、期限で拾い続けると、同じ差し戻しと同じ理由の行が毎回出る。担当を「ユーザー」にし、根拠の欄と Issue の番号がある節だけを拾わず、数は毎回見せる
- 作れなかったことを、作ったように見せない。終了コードを分け（3）、理由を 1 行出し、帳簿の欄は空のままにする。途中まで作った物は作ったと出し、番号は 1 件作るたびに帳簿に書く
- 答えが来なかった（時間切れ）ときは、作られたかを決められない。その場では作り直さず、次に流したときの「同じタイトルを探す」に任せる
- 無いラベルを付けたときの挙動は文書に無いので、頼らない。ラベルがあるかを先に読み、あるときだけ付ける。それでもラベルで弾かれたら（422）、1 回だけラベル無しで作り直す
- 続けて作るときは、1 件ずつ、間を置く。1 回の上限を決め、残りは次の回に回す
- タイトルと本文は、鍵と個人の情報の検査に通してから出す。検査のツールが無いときは、出さない
- フックはネットワークを使えないので、「リポジトリの Issue が切られている」は、作るツールが記録に残し、フックはその記録を読む。記録には期限を付ける（設定が変わったら、確かめ直す）
- 閉じるのは API ではなく、直した PR の本文かコミットメッセージの `Fixes #N`。1 つの Issue を 2 つの節が指しているときは、両方が直るまで閉じる行を出さない
- 閉じる行は、出す前に相手を確かめる。項目が並ぶ入れ物の Issue に `Fixes #N` を出すと、1 項目を直した PR が入れ物ごと閉じる。項目の番号の形（数字だけ、英字で始まる）を狭く決めると、項目を Issue そのものと読み違える
- 担当の名前は、直っていることの証拠にならない。担当の欄の時刻から期限を過ぎても状態が進まない節は、担当の無い物と同じに扱う

使えない場合と限界:
- `gh` が無い環境と、Issue を作る権限の無い鍵では作れない。終了コード 3 と理由の 1 行で終わる
- 2 つのセッションが同時に流すと、どちらも「同じタイトルは無い」と読んで、二重に作ることがある（一覧を読んでから作るまでの間は守られない）
- Issue と PR が 3000 件を超えるリポジトリでは、同じタイトルが無いことを確かめきれないので、作らない
- 閉じる語は、デフォルトのブランチへのマージでだけ効く。作業のブランチどうしのマージでは閉じない
- 担当の期限は、担当の欄の時刻だけで数える。直している途中かどうかは見ないので、期限より長くかかる直しでは、着け直しが要る

## アルゴリズム
入力は、帳簿（docs/reports/bugs.md）と、リポジトリ（owner/repo）。出力は、作った Issue の番号を書いた帳簿と、1 件 1 行の結果と、終了コード。
1. 帳簿から、直していない（修正済みでも対象外でもない）節のうち、Issue の無い節を集める。Issue があるのは、「Issue」の欄に `#N` がある節と、「知った所」に `Issue #N` がある節
2. `repos/<repo>` を読み、`has_issues` が false なら、記録に残して 1 行で知らせ、0 で終える
3. `repos/<repo>/issues?state=all` を全部読み、タイトルが `[バグ][重さ] B-NNN` の形の Issue（PR は除く）を、帳簿の番号ごとに集める
4. `repos/<repo>/labels/bug` を読み、ラベルがあるかを決める
5. 節ごとに、次の順で進める
   1. 同じ番号の Issue があり、タイトルの文も同じなら、その番号を帳簿に書く（open を先に選ぶ）。タイトルの文が違えば、止めて 1 行出す
   2. タイトルと本文を作り、1 行ずつ、鍵の検査と、個人の情報の検査に通す。重大があれば、止めて理由（検査の名前だけ）を出す
   3. 作った数が上限（20）に達していれば、残す
   4. 2 件目からは間（2 秒）を置き、`gh api -X POST repos/<repo>/issues -f title=<タイトル> -F body=@<ファイル> [-f labels[]=bug]` で作る。422 でラベルを付けていたら、間を置いてラベル無しで 1 回だけ作り直す
   5. 答えの `number` を、帳簿の節の「Issue」の欄に書く
6. 数の行（作った、すでにあって帳簿に書いた、止めた、残り）を出す。止めた節か残した節があれば 1、無ければ 0
端の場合:
- `gh` が無い、API の失敗、帳簿に番号を書けない。途中まで作った数を出してから、`❌ Issue: 作れない（理由）` と終了コード 3
- 答えが来なかった。作られたかは分からないと書いて 3。流し直すと、3 の読み出しが同じタイトルを見つける
- 一覧が上限（30 ページ）で切れた。同じタイトルが無いことを確かめきれないので、作らずに 3

閉じる行（`fixes`）: 分かれ目のコミットの帳簿と今の帳簿を比べ、状態が確認待ちか修正済みに進んだ節の Issue の番号を集める。同じ Issue を指す節がほかにあり、それが直っていなければ除く。
入れ物の項目の節（「知った所」が `Issue #N の <英数字で始まる項目の番号>`）は、閉じる側に入れず、`Refs #N（項目）` で出す。
残った番号は `repos/<repo>/issues/<N>` で読み、もう閉じている物は除き、タイトルが「（自動）」で終わる物は `Refs #N` に回す。読めなかった番号は `Fixes #N` のまま出し、読めなかったことを 1 行で知らせる。

担当の期限: 担当の欄の最初の時刻（着け直した節では、今の担当の時刻）から今までの時間が、重さごとの期限（致命的 3 時間、重い 24 時間、軽い 7 日）を超え、状態が未修正か修正中なら、止まっている。時刻が無ければ見つけた日から数え、それも読めなければ止まっている側に数える。
担当の欄が空で、状態が未修正か修正中の節は、担当の無い物。担当が「ユーザー」で始まる節は、時間では数えず、根拠の欄と Issue の番号の両方があれば拾わない。どちらかが無ければ、すぐに拾う。
対象外にした節の Issue は、帳簿に根拠の欄があるときだけ `Closes #N` で出す。

費用: 作る 1 回に、読み出しが 3 回とページの数、書き込みが作る件数。フックは、帳簿と記録のファイルと会話の記録だけを読む（差し戻す場面で約 0.1 秒）。

## 技術
- 場所: `.claude/skills/auto-dev/scripts/issues.py` の `file`（`cmd_file`、`fetch_filed`、`leak_check`、`create_issue`、`write_number`）と `fixes`（`fix_numbers`）
- 場所: `.claude/skills/bug-first/scripts/bugs.py` の `issue_of`（Issue の欄の読み方）と `file_issue`（`--add` が Issue も作る）
- 場所: `.claude/skills/bug-squad/scripts/squad.py` の `stalled`（担当の期限）と `assign`（着け直し）
- 場所: `.claude/skills/bug-squad/hooks/squad_gate.py`（Stop。担当と Issue を 1 本で見て、1 行にまとめる）
- 場所: `.claude/skills/verify-before-done/scripts/precheck.py` の `fixes` の段（注意）
- テスト: `.claude/skills/auto-dev/scripts/test_issues.py`
- テスト: `.claude/skills/bug-squad/scripts/test_squad.py`
- テスト: `.claude/skills/bug-first/scripts/test_bugs.py`
- テスト: `.claude/skills/verify-before-done/scripts/test_precheck.py`

## 実装
- bug-first の「Issue に残す」、bug-squad の「担当の期限」とフックの表、auto-dev の調査の一覧、solo-pr-flow の「出す前の検証」に入れた
- 本物の Issue は作っていない。本物のリポジトリには、読むだけの `--dry-run` を流した（終了コード 0）。出力の始めと終わり:

```
B-015: 作る予定（ラベル bug）
  タイトル: [バグ][重い] B-015 PR とマージを毎回ユーザーに聞く。方針（.claude/policy の auto_merge: true）を読まず、gh api の形の PR 作成とマージは検査の記録も見ない
  | バグの帳簿（`docs/reports/bugs.md`）の B-015 です。
（中略）
Issue（Maguro-JP/Ciel）の予定（--dry-run。作っていません）: 作る 2、すでにあって帳簿に書く 0、止めた 0、残り 0
```

- 偽の `gh` のテストで、作る・二重に作らない・失敗を作ったように見せない・重大のある本文を出さない・上限・ラベル・Issue が切られているリポジトリを見た
- テストの出力: `34 passed`（test_issues.py）、`21 passed`（test_squad.py）、`27 passed`（test_bugs.py）、`43 passed`（test_hooks.py）、`6 passed`（test_issue_gate.py）、`8 passed`（test_precheck.py）
- テストが誤りを捕まえるかの確かめ: コピーの上で、コードを 1 か所ずつ壊した。最初は 51 か所のうち 2 か所を見逃した（前から修正済みの節に閉じる行を出す形と、Issue のある節でも作るツールを呼ぶ形）。確かめを足して、どちらも落ちるのを見た。あとから足した 5 か所は、5 か所とも落ちた
- 実地で分かった不具合（本物の帳簿で `fixes` を流した）: 知った所が「Issue #103 の B2」の節に `Fixes #103` が出た。項目の番号を数字で始まる形だけと決めていたためで、英数字で始まる形に広げ、入れ物ともう閉じている Issue を API で見分ける形に直した
- 作る間が効くかの確かめ: 偽の `gh` で 3 件を作る時間は、間が 0 秒で 0.28 秒、間が 0.6 秒で 1.50 秒（間は 2 件目から 2 回入る）
- 一時のリポジトリで、フックに Stop の JSON を標準入力で渡した出力（終了コード 2。1 行で 339 文字）:

```
担当が止まっている重いバグ（B-001 検索が効かない）が帳簿にある。squad.py --prompts の 1 件 1 本を Agent（run_in_background、isolation: worktree）で立てて --assign で帳簿に書くか（立て済みなら --assign だけ）、「🔵 担当: <着けない理由>」を 1 行足す（bug-squad）。Issue の無いバグ（B-001 検索が効かない）が帳簿にある。python3 .claude/skills/auto-dev/scripts/issues.py file --all で Issue に残すか、作れないときは「❌ Issue: 作れない（<理由>）」を 1 行足す（bug-first）
```

- 同じ入力での時間（7 回の中央）: 前の版は 0.07 秒（担当の欄があるので、会話の記録を読まずに通していた）、今の版は 0.11 秒
