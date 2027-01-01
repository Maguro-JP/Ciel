# Ciel

Claude Code のスキルを作り、集め、直し、配るための公開リポジトリです。

![validate](https://img.shields.io/github/actions/workflow/status/Maguro-JP/Ciel/validate.yml?branch=main)
![License](https://img.shields.io/github/license/Maguro-JP/Ciel)

![スキルを書き、検査し、フックで効かせ、別のリポジトリへ配る流れの図](docs/images/ciel-flow.svg)

名前は『転生したらスライムだった件』の智慧之王から借りています。

## 目次

- [このリポジトリは public です](#このリポジトリは-public-です)
- [特長](#特長)
- [クイックスタート](#クイックスタート)
- [インストール](#インストール)
- [構成](#構成)
- [スキルの形](#スキルの形)
- [使い方](#使い方)
- [新しいスキルを作る](#新しいスキルを作る)
- [開発に使っている物](#開発に使っている物)
- [収録スキル](#収録スキル)
- [文書](#文書)
- [個人設定](#個人設定)
- [貢献とライセンス](#貢献とライセンス)

## このリポジトリは public です

誰でも中身を見られます。更新するときは次を守ります。

- 機密情報（API キー、トークン、パスワード、個人情報、社内の URL やホスト名）を入れない
- 非公開のリポジトリの名前、メールアドレス、セッションやルーティンの ID、費用の数字を書かない。コミットメッセージと PR の本文にも書かない
- コミットの前に `scripts/validate.sh` を通す
- 一度 push した機密情報は、消しても漏れたまま。鍵はローテートする

## 特長

- 1 スキル 1 ディレクトリで、いつ使うかを `description` に書くだけで作れます
- フックが言語の決まりや場面の案内を毎回差し込み、決まりが会話の途中で落ちるのを防ぎます
- `scripts/validate.sh` が、スキルとフックを出す前に機械で検査します
- `skill-sync` で、差分のあるスキルだけを別のリポジトリへ入れ替えられます
- コミットしたスキルは、スマホや Web のセッションにも届きます
- Claude Code のほかの AI のツール（Codex、Gemini CLI、Copilot など）でも、同じスキルを使えます（`.agents/skills` と `AGENTS.md`。`skill-sync` の `other_tools.py`）

## クイックスタート

手元のリポジトリ `my-repo` に、Ciel のスキルとフックを入れます。前提は git と Python 3 です。

1. Ciel を取得します。

   ```bash
   git clone https://github.com/Maguro-JP/Ciel.git
   ```

2. 入る差分を見ます。差分があると終了コード 1 で一覧を出します。

   ```bash
   python3 Ciel/.claude/skills/skill-sync/scripts/sync.py my-repo
   ```

3. 入れます。スキルと、`.claude/settings.json` のフックの登録が書き込まれます。

   ```bash
   python3 Ciel/.claude/skills/skill-sync/scripts/sync.py my-repo --apply
   ```

4. コミットします。コミットしないと、スマホや Web のセッションには反映されません。

   ```bash
   git -C my-repo add .claude && git -C my-repo commit -m "Ciel のスキルを更新"
   ```

5. もう一度 2 のコマンドを流して、何も出ずに終了コード 0 で終われば、最新です。

### Codex Cloud で使う

Ciel には `.agents/skills/<名前>/SKILL.md` を通常ファイルとして登録しています。Cloud の作業環境で Ciel リポジトリとそのファイルのあるブランチを選ぶと、シンボリックリンクなしで検出できます。手順・スクリプト・資料は引き続き `.claude/skills/` の本体を参照します。

別のリポジトリにも同じ入口を配る場合:

```bash
python3 Ciel/.claude/skills/skill-sync/scripts/sync.py my-repo --codex --apply
git -C my-repo add .claude .agents/skills AGENTS.md
```

差分を確認してコミット・push してから、Codex Cloud でそのブランチを選びます。Claude Code 専用フックは Codex では動きません。利用できる機能で必要な検査を明示的に行います。Ciel 本体で `description` を更新したときは、ルートから `python3 .claude/skills/skill-sync/scripts/other_tools.py --codex --apply` で入口を更新します。

`milestones` は大きな目標を検査できる小さな区切りに分け、達成後の次の区切りを決めます。計画だけでも使えます。自動で実装・検証を進めたり、待機中に Issue を確認したりする役は `auto-dev` です。

## インストール

必要なのは git と Python 3 だけです。取り込みには、用途に応じて 2 つのツールがあります。

```bash
git clone https://github.com/Maguro-JP/Ciel.git
./Ciel/scripts/install.sh                               # 置けるスキルの一覧を出す
./Ciel/scripts/install.sh --all /path/to/repo           # 全部置く
python3 Ciel/.claude/skills/skill-sync/scripts/sync.py /path/to/repo --apply   # 差分だけ入れ替える（フックも）
```

更新するときは Ciel で `git pull` してから、同じコマンドをもう一度流します。
取り込みと更新の詳しい手順は [docs/USAGE.md](docs/USAGE.md) にあります。

## 構成

```
.claude/skills/        スキル本体（1 スキル = 1 ディレクトリ）。Ciel 自身でも効く
.claude/hooks/         全リポジトリに配るフック（言語の決まり、場面の案内、失敗の記録の差し込み）
.claude/settings.json  フックの登録
.agents/skills/        ほかの AI のツールが探す置き場（Ciel では通常ファイルの入口。配布先も --codex で同じ形式）
AGENTS.md              ほかの AI のツールが最初に読む入口（決まり、スキルの一覧、引き継ぎと連絡）
templates/             新しいスキルのひな形と、個人設定のひな形
scripts/               validate.sh（検証）、install.sh（取り込み）、hooks-smoke.py（フックの煙テスト）、run-tests.py（テストを 1 本ずつ動かす）、コーパスの収集と解析
docs/                  設計方針、使い方、権限の層、振る舞いの対応表、出典、報告
```

## スキルの形

各スキルは `.claude/skills/<skill-name>/SKILL.md` を持ちます。冒頭は YAML の frontmatter です。

```markdown
---
name: skill-name
description: いつこのスキルを使うか。発動の条件を具体的に書く。
---

# Skill Name
本文（手順、原則、例）
```

- `name` はディレクトリ名と一致させる（小文字とハイフン）
- `description` には発動の条件を書く。「何ができるか」より「いつ使うか」
- 補助ファイルは `references/` `scripts/` `hooks/` に置き、SKILL.md から参照する

## 使い方

```bash
git clone https://github.com/Maguro-JP/Ciel.git
./Ciel/scripts/install.sh <skill-name> ~/               # 自分の PC の全プロジェクトで使う
./Ciel/scripts/install.sh <skill-name> /path/to/repo    # そのリポジトリで使う（コミットが要る）
```

スマホや Web のセッションで使うには、リポジトリの `.claude/skills/` に入れてコミットします。
`~/.claude/` に置いたものはその機械の中だけで、リモートのセッションには引き継がれません。
取り込みと更新の詳しい手順は [docs/USAGE.md](docs/USAGE.md) にあります。

## 新しいスキルを作る

```bash
cp -r templates/skill-template .claude/skills/my-new-skill
$EDITOR .claude/skills/my-new-skill/SKILL.md
./scripts/validate.sh
```

作る前に公開されているスキルを探し、使えるなら取り込んで直します。出典は [docs/SOURCES.md](docs/SOURCES.md) に書きます。

## 開発に使っている物

- 言語は Python 3 と Bash です。Python の道具は標準ライブラリだけで動きます。入っていれば使う任意の物が 2 つあります（日本語の形態素解析の fugashi と、スクリーンショットを撮る Playwright）
- 開発は Claude Code で進めています。決まりは `CLAUDE.md` と、スキルとフックの形で配っています
- CI は GitHub Actions で、`scripts/validate.sh` と、テストを 1 本ずつ動かす `scripts/run-tests.py` を流します
- 検査の道具は、入っていれば使います。ruff、bandit、semgrep、shellcheck、detect-secrets、gitleaks、pip-audit、eslint、tsc、pytest、markdownlint、markdown-link-check です。一覧と入れ方は `.claude/skills/code-check/scripts/tools.py` にあります
- 試験は Python の unittest です

## 収録スキル

姿勢と指示

| スキル | 用途 |
|---|---|
| [`work-style`](.claude/skills/work-style/) | 仕事の進め方。確認してから動く、1 つずつ、動かしてから完了と言う、確かめていないことは言わない |
| [`follow-instructions`](.claude/skills/follow-instructions/) | 指示に従う。ユーザーの一言をスキルやチェックより上に置き、訂正は 1 文で認めて言われた通りに直す。AI は自分に権限を付与しない |
| [`prompt-from-context`](.claude/skills/prompt-from-context/) | 短い一言を、前の文脈から全文のプロンプトにしてから動く。聞き返さない |
| [`user-emotion`](.claude/skills/user-emotion/) | ユーザーの一言から感情（いらだち、怒り、急かし、失望、承認）を読み、謝らず・聞き返さず・1〜2 行で動くなど動き方を変える。同じ指示の 2 回目を数える。フックが毎ターン読む |
| [`finish-first`](.claude/skills/finish-first/) | 成果物を 1 つずつ完成させる。完成条件を先に書き、戻せる判断はデフォルトで進める |
| [`lessons`](.claude/skills/lessons/) | 失敗の記録。場面・起きたこと・判定の誤り・次から の 4 行で残し、開始時と、同じ場面に来たときに、フックが差し込む |
| [`token-efficiency`](.claude/skills/token-efficiency/) | トークンと文脈を節約する。フックの差し込み量を測る |
| [`background-first`](.claude/skills/background-first/) | ユーザーが優先。長い処理は裏で動かし、ターンを短く終える。フックが前面の長いコマンドを止める |
| [`common-sense`](.claude/skills/common-sense/) | 当たり前のことをやる、おかしいことをおかしいと思う、疑問は調べる、自分の知識は古いと認識する。フックが今日の日付を出し、調べていない推測、原因の行の無い先延ばし、マージのあとの止まりを差し戻し、同じ失敗と記憶で書いた依存を知らせる |
| [`bug-first`](.claude/skills/bug-first/) | 何よりもバグ修正を優先させる。特に致命的なバグ、クラッシュや操作不能、破損や漏洩等は即修正版を出す。重さを決めて帳簿（docs/reports/bugs.md）と GitHub の Issue に残し、致命的は今の作業を止め、再現するテストを先に書いて直し、版を上げて Release まで出す |
| [`bug-squad`](.claude/skills/bug-squad/) | 不具合やバグの直しを、確実にそしてスピードで。帳簿の 1 件に 1 本の担当（Agent）を着けて並列で直させる。担当の無い致命的・重いを残したまま作業を進めて終えるターンを Stop フックが差し戻す。担当の名前を書いたまま期限を過ぎた件と、Issue の無いバグも、同じフックが通さない |

出す前の検証

| スキル | 用途 |
|---|---|
| [`verify-before-done`](.claude/skills/verify-before-done/) | 完了の語をツールの出力と照合し、書いたあとの読み直しとコミット前の差分の読みを求める Stop フック。PR・マージ・main への push の前の precheck と確認ゲート |
| [`secret-leak-check`](.claude/skills/secret-leak-check/) | 機密情報の混入を調べ、漏れたときの順序を案内する |
| [`content-audit`](.claude/skills/content-audit/) | 人に見られる前に中身を精査する。名前、ID、費用、履歴、GitHub 側、不快な表現 |
| [`ja-proofread`](.claude/skills/ja-proofread/) | 日本語の精度を上げる。文字の混入、翻訳調、訳語、表記ゆれ |
| [`user-terms`](.claude/skills/user-terms/) | 略語・訳語・造語を、ユーザーが使った語に直す。Stop フックが会話を止め、precheck が文書を注意として出す |
| [`vuln-watch`](.claude/skills/vuln-watch/) | 脆弱性の見張り。全リポジトリの依存を棚卸しし、OSV と悪用済み一覧と JVN に突き合わせ、新しいものを周知して更新を用意する |
| [`docs-upkeep`](.claude/skills/docs-upkeep/) | README と docs を今のリポジトリに合わせる。壊れたリンク、無いファイル、一覧の抜け、辿れない文書を止める |
| [`readme-showcase`](.claude/skills/readme-showcase/) | 魅せる README。一目で分かる・動かしたくなる・信用できる。根拠のあるバッジとスクリーンショット、5 手以内のクイックスタート。readme_check.py が全項目で点数を出す |

PR と CI

| スキル | 用途 |
|---|---|
| [`solo-pr-flow`](.claude/skills/solo-pr-flow/) | 出す前の検証（precheck と Actions）を通したら、聞かずに PR の作成・マージ・後片付けまで通す。❓ で聞くのは方針で要るときなどだけ |
| [`ci-triage`](.claude/skills/ci-triage/) | GitHub のチェックを読み、落ちたステップまで特定して対処する |
| [`workspace-policy`](.claude/skills/workspace-policy/) | リポジトリでの進め方を一度だけ決めて記録する |
| [`tidy`](.claude/skills/tidy/) | 散らかさない決まり、月に 1 回の整理整頓、使い終えたブランチやルーティンの整理整頓 |
| [`repo-management`](.claude/skills/repo-management/) | リポジトリを正しく管理する 12 段（土台・方針・README・文書・鍵・公開の精査・依存の脆弱性・整理整頓・出し方・バグやクラッシュ・不具合や脆弱性・情報の扱いや漏洩）。repo_check.py が 1 つの表にする |
| [`code-check`](.claude/skills/code-check/) | 作った物のバグやクラッシュ・不具合や脆弱性・情報の扱いや漏洩を、実績のあるツール（ruff、bandit、semgrep、shellcheck、detect-secrets、gitleaks、pip-audit、npm audit）で機械で確認する。書き込みのたびのフック、precheck の NG、repo-management の段 |
| [`no-fake`](.claude/skills/no-fake/) | コーディングが出来ない・出来ているように見せるだけ・バグも放置・わかっていてわざと壊す、を抑える。見せかけを作らない（置き場のままの実装、握りつぶし、偽のデータ、テストの見せかけ、配線されていない物）、動かして見せる、壊さない（変える前の状態を測る、消した物を数える、検査を弱めない）。`fake_scan.py` が形を拾い、フックが知らせて差し戻し、precheck が重大で止める |
| [`actions-watch`](.claude/skills/actions-watch/) | GitHub Actions の通知を必ず受け取る。PR を作ったら購読し、終わる前にマージせず、終わったら結果を書き、通ったら聞かずにマージする。Stop と PreToolUse のフックが順番を止める |
| [`research-to-tech`](.claude/skills/research-to-tech/) | 調べ物を、情報で終わらせずに知識・アルゴリズム・技術・実装まで進めて docs/knowledge/tech/ に残す。段を機械で数え、Stop フックが知識に残さない開発を止める |

自律開発と定期実行

| スキル | 用途 |
|---|---|
| [`auto-dev`](.claude/skills/auto-dev/) | 自律的に開発を進める。時間制限と優先の指示を受け取り、止まる条件を持つ。親は取りまとめだけで、バグ探し・バグの担当・改善・開発は Agent ツールのエージェントがする。Stop フックが、エージェントが 0 本のまま終えるサイクルを差し戻す。サイクルの最初に open の Issue を読んでバグを帳簿に写し、読まないまま進むサイクルも Stop フックが差し戻す。帳簿のバグを Issue に残すツール（`issues.py file`）も持つ |
| [`milestones`](.claude/skills/milestones/) | 大きな目標を検証できる小さな区切りに分け、達成の根拠から次の区切りを一つ選ぶ。計画だけでも使える |
| [`long-dev`](.claude/skills/long-dev/) | 終わりのない自律開発。auto-dev をルーティンで回し続け、常に自律して、常にエージェントを稼働させる。古い決まりのまま残ったルーティンの文には、フックが今の決まりを知らせ、文を直すまでそのターンを差し戻します（直した全文は `routine_fix.py` が出します） |
| [`dev-report`](.claude/skills/dev-report/) | 日報・週報・月報 |
| [`scheduler`](.claude/skills/scheduler/) | ルーティンの作成・一覧・停止と cron の決まり |
| [`patrol`](.claude/skills/patrol/) | 自律開発を回しているリポジトリ全部の状態を 1 つの表で見る |
| [`pending`](.claude/skills/pending/) | 自律開発が脇に置いた判断待ちを、リポジトリを横断して見る・答える |
| [`session-watch`](.claude/skills/session-watch/) | AI が作ったセッションとルーティンのサボり・止まり・無駄を判定し、催促する・待機する・消す。人のセッションには触らない |
| [`feedback-session`](.claude/skills/feedback-session/) | セッションをフィードバック専用に整える。1 トピック 1 セッション 1 ブランチ |
| [`self-learn`](.claude/skills/self-learn/) | 知らないことを調べて身につけ、次から使える形で残す |

アプリと模型

| スキル | 用途 |
|---|---|
| [`desktop-app`](.claude/skills/desktop-app/) | アプリはウィンドウで開き、機能は画面に置く。CLI ではなく GUI、ブラウザではなくアプリケーション |
| [`ui-design`](.claude/skills/ui-design/) | UI はインテュイティブ・ユーザーフレンドリー・ストレスフリー。手数を数え、初めての人として歩いて確かめる。フックが書き込みのたびに検査する |
| [`shared-models`](.claude/skills/shared-models/) | AI の模型の置き場を 1 か所にそろえる |

スキルの管理

| スキル | 用途 |
|---|---|
| [`skill-sync`](.claude/skills/skill-sync/) | Ciel のスキルをリポジトリに取り込む。差分があるものだけ入れ替える |
| [`skill-audit`](.claude/skills/skill-audit/) | 既存スキルを「発動しない / 誤爆する / 肥大化 / 干渉」で診断する |
| [`skill-master`](.claude/skills/skill-master/) | スキルがあること・使えること・どんなスキルがあってどう使うかを AI に知らせ、場面で呼ばせ、使い方を忘れさせない。フックが、場面に当たるのにまだ呼んでいないスキルを、一覧では切れている description の全文と一緒に 1 回知らせ、呼んだ物を控えて、文脈をまとめ直したあとに知らせる。使われ方は、週 1 回の skill-upkeep が数える |
| [`skill-request`](.claude/skills/skill-request/) | どのセッションからでも、そのリポジトリの docs/reports/skill-requests.md にスキルの要請を書き、Ciel が集めて作る・配る・状態を書き戻す |
| [`handoff-talk`](.claude/skills/handoff-talk/) | AI どうしが、リポジトリの専用のブランチ claude/handoff-talk を通して、引き継ぎと連絡を読み書きする。作業の木には触らない。main に入っていない作業のブランチが残っていれば知らせる。ほかの AI のツールも、ブランチの README と AGENTS.md の節から参加できる |
| [`work-together`](.claude/skills/work-together/) | 複数の AI や人が、同じリポジトリで同時に作業しても、互いの作業を壊さない。始める前にだれが動いているかを見て作業を宣言し、フックが、人や AI の物を巻き込む・捨てる・上書きする・消す操作を、相手の物があるときだけ止める |
| [`skill-upkeep`](.claude/skills/skill-upkeep/) | セッションを観察してスキルを直し、新しく作る。Ciel 自身の自律開発 |
| [`repo-bootstrap`](.claude/skills/repo-bootstrap/) | リポジトリに CLAUDE.md、フック、スキル、最小の CI を一度で置く |

## 文書

| 文書 | 何 |
|---|---|
| [docs/USAGE.md](docs/USAGE.md) | 取り込み方、呼び出し方、スキル一覧と発動の条件、方針のファイル、更新の仕方 |
| [docs/GUIDELINES.md](docs/GUIDELINES.md) | スキルの設計方針と、スキルどうしの干渉と優先 |
| [docs/PERMISSIONS.md](docs/PERMISSIONS.md) | 権限と許可の層。何が止めるか、どう直すか |
| [docs/BEHAVIOR.md](docs/BEHAVIOR.md) | 指摘された振る舞いと、それを止める仕組みの対応 |
| [docs/SOURCES.md](docs/SOURCES.md) | 取り込んだ公開スキルの出典とライセンス |
| [docs/OBSERVATIONS.md](docs/OBSERVATIONS.md) | 公開スキルを実測した観察記録 |
| [docs/reports/](docs/reports/) | 成果物の表と週報 |

## 個人設定

言語や応答の書き方のような、常に効いてほしい好みは `~/.claude/CLAUDE.md` に置きます。
ひな形は [templates/personal-CLAUDE.md](templates/personal-CLAUDE.md) です。

```bash
cat templates/personal-CLAUDE.md >> ~/.claude/CLAUDE.md
```

## 貢献とライセンス

[CONTRIBUTING.md](CONTRIBUTING.md) を読んでから PR を送ってください。ライセンスは [MIT](LICENSE) です。
