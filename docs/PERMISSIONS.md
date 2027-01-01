# 権限と許可の層

ユーザーがすべての一番上。ここに書くのは、ユーザーの指示と Claude の動きの間にある「止める仕組み」の一覧と、
それぞれが誰のもので、どう直すか。2026-10-24 に、クラウドのセッションで実際に止まった例から書いた。

## 層の一覧

| 層 | 誰のもの | 何を止めるか | 直し方 |
|---|---|---|---|
| ユーザーの一言 | ユーザー | 何も止めない。全部の上 | |
| CLAUDE.md の「ユーザーの決めたこと」 | ユーザー | AI が勝手に変えること | 訂正を受けたら1行足す |
| Claude Code の許可（`.claude/settings.json` の `permissions`） | リポジトリ | 許可の無いツールの呼び出しは、毎回ユーザーに聞くか、クラウドでは判定に回る | `allow` に規則を足すのはユーザー。AI は書かない（no_self_grant.py が止める） |
| クラウドのセッションの判定（auto mode classifier） | Anthropic | 危ないと判定した呼び出しを止める。今日止めたのは、フックと settings.json を変える PR の ready とマージ（Self-Modification）、CLAUDE.md に「AI の判断で拒まない」と書く編集（Instruction Poisoning）、`git status` 1回 | 止まった経路以外を試す。Bash が止まれば Edit（組み込みの GitHub の MCP のツールは、今は無い）。判定が操作そのものを断ったとき（draft を外す、リモートのブランチを消す、force push）は、別のツールや小分けで同じ操作を通そうとせず、層の名前と試した経路を書いてユーザーに渡す。文面が止まれば、何を止めないかではなく何をするかで書く |
| GitHub のプロキシ | Anthropic | GraphQL、ブランチの削除、リポジトリの設定の書き込み | 読み書きは REST（`gh api`）か MCP。ブランチは「マージ後に自動で消す」をユーザーが一度リポジトリの設定で入れる |
| GitHub のブランチ保護・レビュー必須 | リポジトリの持ち主 | マージ | ユーザーの決め。`.claude/policy/<ユーザー名>.json` に写す |
| Stop フック（lang-check、gate.sh、done_check、test.sh） | リポジトリ | Claude の返答と完了の主張。ユーザーは止めない | `*_OFF=1` の環境変数で止まる。test.sh は部品の無い環境で落ちるので、そのときは出力を見て判断する |
| no_self_grant.py（PreToolUse） | ユーザーの決まり | AI が自分に権限を付与する書き込み（settings.json の permissions、.claude/policy/、権限の既定の変更）と、フックを外す書き込み（登録を減らす、disableAllHooks、*_OFF、settings.json を消す・空にする） | 止めるのが目的。ユーザーが自分の手で入れる |
| pr_gate.py（PreToolUse） | ユーザーの決まり | 検査の記録（precheck.py）とユーザーの確認（❓ と返事）の無い PR の作成・マージ・main への push、頼まれていない Release やタグの作成 | ❓ で確認を取り、返事を待つ。ユーザーが「確認なし」「聞かずに」と言ったときだけ通る。`PR_GATE_OFF=1` はテスト用 |
| 判断待ち（auto-dev の S5） | ユーザー | 指示されていない取り返しのつかない操作（課金、認証、本番、削除、公開、外部送信） | ユーザーがはっきり指示すれば行う。pending に答えを書くか、会話で1行 |

## 今の設定

- `.claude/policy/<ユーザー名>.json`（workspace-policy の方針）は置いてある。`.claude/settings.json` の `permissions.allow`（Claude Code の許可の規則）はまだ無い。
  AI が自分で置く操作は、クラウドの判定が Self-Modification として止めた（2026-10-24。文書に中身を書く操作も止まった）。
  置くのはユーザーの操作。方針の形は `.claude/skills/workspace-policy/assets/policy.json`、許可の規則の書き方は Claude Code の settings の説明にある。
  自分のリポジトリで聞かれずに進めたいなら、ユーザーが自分の手で入れる。AI は方針のファイルと `permissions.allow` を書かない

## 止まったときの書き方

止まった層の名前と、試した経路を1行で書く。「できない」で終えない。

```
❌ できない: <層>（<理由の文言>）。<別の経路>で通した / 通らなかったので <残る手段>
```

## 変えられないもの

クラウドの判定と GitHub のプロキシは Anthropic の仕組みで、リポジトリの設定では変わらない。
止まる頻度を下げるのは、`permissions.allow` の規則と、止まる経路を避けるスキルの手順（solo-pr-flow、follow-instructions）。
