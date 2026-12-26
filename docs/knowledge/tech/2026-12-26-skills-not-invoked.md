# スキルが呼ばれない原因（一覧の枠、名前だけの知らせ、まとめ直し）と、場面で呼ばせるフック

- 日付: 2026-12-26
- 語: スキル,Skill,一覧,description,skill_listing,まとめ直し,compact,フック,知らせ,使われ方

## 情報

- Claude Code のスキルの一覧は、文脈の 1% の枠に合わせて、description を切る・落とす。変える設定は `skillListingBudgetFraction`、環境変数 `SLASH_COMMAND_TOOL_CHAR_BUDGET`、スキルごとの `skillOverrides`（`"name-only"`）、1 件の上限 `skillListingMaxDescChars`（https://code.claude.com/docs/en/skills 、2026-12-26 に読んだ。設定は、動かして確かめていない）
- Skill ツールで呼んだスキルの本文は、文脈に残る。まとめ直しのあとは、スキルごとにいちばん新しい呼び出しが、先頭の 5,000 トークンずつ、合計 25,000 トークンまで、新しい順に付け直される。Read で読んだ本文は、付け直されない（同じ文書、同じ日）
- 「毎回守らせる決まりは、フックに移す」（同じ文書）
- 公開されているスキルの集まり obra/superpowers の using-superpowers（MIT License。https://raw.githubusercontent.com/obra/superpowers/main/skills/using-superpowers/SKILL.md と https://raw.githubusercontent.com/obra/superpowers/main/hooks/session-start 、2026-12-26 に読んだ）は、セッションの始めのフックで、スキルの使い方のスキルを全文差し込む。「返事や作業の前に、当たるスキルを呼ぶ」という決まりと、読まずに済ませる言い訳の表を持つ
- 公開されている実測（https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably と https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals 、2026-12-26 に読んだ。自分では測り直していない）: 実物の Claude Code に 22 個のプロンプトを 2 回ずつ流すと、フック無しは 55% と 50%、スキルの名前を 1 行出すだけのフックは 59% と 50%、候補ごとに当たるかを決めさせてから呼ばせるフックは 100% と 100% だった。難しい 24 個では 75% で、当たらない 5 個は 5 個とも呼ばなかった
- 手元で測った（2026-12-26、Claude Code 2.1.358、このリポジトリの長い 1 つのセッションの会話の記録）: ツールの呼び出し 865 回、まとめ直し 10 回のあいだに、Skill ツールでスキルを呼んだのは 0 回、SKILL.md を Read か Bash で読んだのは 20 本で 116 回、1 回も開かれなかったスキルは 27 本だった。一覧に出ていたスキルのうち、このリポジトリの 47 本は、全部が途中で切れていて、description の全文の 30% だけが見えていた（出ていたのは、先頭の 54〜113 文字）
- 会話の記録では、一覧は `type: attachment` の `attachment.type: skill_listing`（`content`、`skillCount`、`isInitial`）で、始まりと、まとめ直しのたびに 1 件残る。まとめ直しは `type: system` の `subtype: compact_boundary`（同じ記録で見た）
- ルーティンの文は、通知を読むツールの結果（`notifications[].origin` が `trigger_fire`）として届き、UserPromptSubmit のフックは動かない（[ルーティンのプロンプトの届き方](2026-12-05-routine-prompt-delivery.md)）
- セッションの途中で足したスキルは、足した直後に、description の全文と一緒に 1 回知らされた。そのあとのまとめ直しで出し直された一覧には、そのスキルの行が無かった（同じセッションで 1 回見た。原因は調べていない）

## 知識

スキルが使われない原因は、仕組みの 3 つの穴にある。

1. 知らない。スキルの数が増えると、一覧の description が切られ、「〜と言われたとき」の合図が読めなくなる。枠は、スキルの数（ほかのプラグインの物を含む）で決まるので、1 本ずつ description を直しても戻らない。先頭の約 90 文字に、いちばん多い場面を置くことと、切れた先を別の経路（フック）で出すことで補う
2. 呼ばない。場面でスキルの名前を出すだけでは、呼ばれる割合は変わらない。候補ごとに「当たるか」を決めさせ、当たる物を呼んでから作業に入らせる形にすると、呼ばれる。決めさせる形は、当たらない物を呼ばないことにも効く
3. 忘れる。Read で読んだ本文は、まとめ直しで消える。Skill ツールで呼んだ本文だけが残る。長いセッションでは、読み直しが増える（手元では 116 回）か、読まずに自己流で進む

使えない所と限界:

- Skill ツールで呼んだ本文は、そのあとの全部の往復に載る。何本も呼ぶと重くなるので、「手順に沿って作業する物だけを呼ぶ。使うかを決める・要点だけなら、要点を出す道具で済ませる」と分ける
- フックは知らせるだけで、呼ぶかどうかは AI が決める。知らせを出しても呼ばれない場面は残るので、数えて、場面の表を直す
- 一覧の枠そのもの（ほかのプラグインのスキルを名前だけにする、枠を広げる）は、設定で変えられるが、全部のセッションに効くので、ユーザーが決める
- フックの入力から、文脈に何が残っているかは見えない。控えは、Skill・Read の呼び出しと、まとめ直しの回数から推し量った物
- 一部だけ読んだ形（sed や grep、範囲を指定した Read）を「読んだ」に数えると、知らせが止まり、読み直すだけで呼ばない今までの形に戻る。読んだ物にするのは、Skill ツールと、全文の Read だけにする
- 知らせは 1 つの文脈に 1 回なので、偽の知らせ（文書やコミットメッセージの中の `git push` の語）は、本物の場面の知らせを消す。場面は、これから動かす物（プログラムと引数）だけから読む（書いている途中のフックが、ヒアドキュメントの中の語で push の場面を、grep の引数に出たスクリプトの名前で配布の場面を知らせたのを、同じセッションで 1 回ずつ見た）

## アルゴリズム

入力は、フックの入力（イベントの名前、セッションの ID、ツールの名前と入力と結果、ユーザーの一言）。出力は、差し込む 1 行（無ければ何も出さない）と、控え。

1. エージェントの中（`agent_id` がある）と、止める設定（`SKILL_MASTER_OFF=1`）では、何もしない
2. 控えを読む（セッションごとの `told`: 知らせたスキルと時刻、`loaded`: 読んだスキルと、読み方（Skill か Read）と、SKILL.md のハッシュ）
3. SessionStart
   1. まとめ直し（`source` が `compact`）のとき: `loaded` のうち、Read の物を消す。Skill の物を新しい順に並べ、1 本を min（大きさ, 5,000）トークンとして、合計 25,000 を超えた先を消す。残った物を「呼んであった物」として出す
   2. それ以外のとき: 始まりと `/clear` では控えを空にし、再開では残す。この 7 日の git の記録から、足された・変わった SKILL.md の名前を出す（配布で入った物も、ここに出る）
   3. どちらでも `told` を空にし、使い方の 1 行を先頭に出す。全体を 130 文字に収める
4. UserPromptSubmit: 一言が `/名前` で始まれば、そのスキルを Skill で読んだ物として控える。そうでなければ、候補 =（一言に名前がそのまま書かれたスキル）＋（場面の表 skill-nudge.sh を動かして、出力に名前が出たスキル）
5. PreToolUse: Bash のコマンドが SKILL.md を読む形なら、使われ方に数える（読んだ物にはしない）。場面の表（`scenes.tsv`。種類は cmd・git・file・tool、正規表現、場面、スキル）の上から、最初に当たった行のスキルを候補にする。コマンドは、ヒアドキュメントの中身を除いてから読み、git のサブコマンドは、シェルの語に分けて取り出す（echo と printf の引数は読まない。語に分けられないときは、空白で分ける）
6. PostToolUse: Skill なら Skill で、SKILL.md の全文の Read なら Read で、読んだ物として控える（範囲を指定した Read は、使われ方に数えるだけ）。通知を読むツールなら、`origin` が `trigger_fire` の本文に名前が書かれたスキルを候補にする
7. 候補から、`told` にある物と、`loaded` にあってハッシュが今と同じ物を除く。3 本までを残す。残らなければ、何も出さない
8. 出す。一言の場面は、名前だけの短い 1 行（300 文字まで）。ツールとルーティンの場面は、1 本目の description の全文を付ける（700 文字まで）。どちらも「当たるかを決め、手順を使う物は、作業の前に Skill ツールで呼ぶ」で終える。`loaded` にあってハッシュが変わった物は「呼んだあとに中身が変わった」と出す
9. 出したスキルを `told` に足し、使われ方の控え（`log.jsonl`）に 1 行足す
10. どの段で例外が出ても、終了コード 0 で終える（止めない）

端の場合: 場面の表のファイルが無いリポジトリ（名前の書かれた物だけを知らせる）。入っていないスキルの行（飛ばす）。同じスキルを Read と Skill の両方で読んだ（Skill を残す）。控えの置き場に書けない（知らせだけ出す）。

費用: 1 回の呼び出しで、python の起動 1 回と、SKILL.md の frontmatter の読み込み。一言のときだけ、場面の表を 1 回動かす。差し込みは、1 本のスキルにつき 1 つの文脈で 1 回。

## 技術

- 場所: `.claude/skills/skill-master/hooks/teach.py`（フック）、`.claude/skills/skill-master/scripts/skills.py`（`map`、`find`、`show`、`usage`、`seen`、`check`）、`.claude/skills/skill-master/references/scenes.tsv`（場面の表）、`.claude/skills/skill-master/references/flow.tsv`（段ごとの地図）
- テスト: `.claude/skills/skill-master/scripts/test_teach.py`（場面で 1 回だけ知らせる、呼んだ物は知らせない、中身が変わったらもう 1 回、まとめ直しで Read は消えて Skill は残る、ルーティンの文、壊れた入力で止めない）、`.claude/skills/skill-master/scripts/test_skills.py`（地図と場面の表とフックの登録が今のリポジトリに合う、使われ方と一覧の見え方を会話の記録から数える）
- 使い方: `python3 .claude/skills/skill-master/scripts/skills.py map`、`find <語>`、`show <名前>`、`usage --days 7 --transcript auto`、`seen`、`check`

## 実装

- `.claude/settings.json` と、配るひな形（`repo-bootstrap/templates/settings.json`）に、4 つのイベント（SessionStart、UserPromptSubmit、PreToolUse、PostToolUse）で登録した。配った先には、skill-sync が、ひな形にあって手元に無い登録を足す
- 場面の表（`.claude/hooks/skill-nudge.sh`）に、このスキルの行を足した。`scripts/validate.sh` に、地図・場面の表・登録を見る段を足した。週 1 回の skill-upkeep の観察に、使われ方を数える手順を足した
- このリポジトリのセッションで動いた出力（2026-12-26、登録のあと）:

```
（まとめ直しのあとの始めの行）
スキル: 場面に当たる物は、作業の前に Skill ツールで呼ぶ（Read で読むと、まとめ直しで消える。使い方は skill-master）
読んだだけで消えた物: skill-upkeep

（SKILL.md を編集する呼び出しの前）
スキル（場面: スキルを書く・直す）: skill-audit を、このセッションでまだ呼んでいない。description の全文: 既存の Claude スキル（SKILL.md）を診断・改善するとき。（中略）／当たるかを決め、この手順で進めるなら、Skill ツールで呼ぶ（Read で読まない。skill-master）

（Skill ツールで呼んだあとの控え）
{"ev": "told", "skill": "skill-audit", "scene": "スキルを書く・直す", ...}
{"ev": "loaded", "skill": "skill-audit", "via": "Skill", ...}

（skills.py seen）
一覧に出ているスキル 126 本（このリポジトリの物 47 本、ほか 79 本）
このリポジトリの description は、全文 13904 文字のうち 4143 文字（30%）が見えている。途中で切れている物 47 本
```

- 確かめていない: 配った先のリポジトリのセッションで、知らせのあとに Skill ツールが呼ばれる割合（控えは、そのコンテナの中にあり、ここからは読めない）。設定（`skillOverrides`、`skillListingBudgetFraction`）を変えたときの一覧の見え方。Windows での動き
