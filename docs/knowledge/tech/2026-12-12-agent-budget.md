# エージェントの消費は「往復の数 × 文脈の大きさ」で増える（記録から測って、フックで予算を掛ける）

- 日付: 2026-12-12
- 語: エージェント,サブ,予算,トークン,消費,往復,文脈,effort,エフォート,model,opus,agent_id,PreToolUse,SendMessage,fork,create_session,compact

## 情報

- 公式の文書「Hooks」（https://code.claude.com/docs/en/hooks 。2026-12-12 に読んだ）: 設定のフックは、エージェントの中でも動く。エージェントの中で動いたときの入力には、`agent_id` と `agent_type` が入る。`transcript_path` は親の記録で、SubagentStop には `agent_transcript_path` も入る。matcher は、省く・`""`・`"*"` で全部に当たる
- 公式の文書「Model configuration」（https://code.claude.com/docs/en/model-config 。同じ日に読んだ）: エフォートの既定は、Fable 5.2・Opus 5.5・Sonnet 5.5・Haiku 5.5 が `medium`。エフォートを決めていないエージェントは、親と同じモデルなら、セッションで選んだエフォートで動く。別のモデルなら、その値は効かない
- Agent ツールの説明（このセッションのツールの定義）: `model` を省くと、エージェントの定義のモデル、無ければ親のモデルで動く。`subagent_type` が `fork` のエージェントは、親の文脈を全部引き継ぎ、親と同じモデルと親のエフォートで動く
- 公式の文書「Environment variables」（https://code.claude.com/docs/en/env-vars 。同じ日に読んだ）: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` は、文脈がどこまで埋まったら compact するかをトークンの数（100000 以上）で決める。`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` は、その窓の何 % で compact するかを決め、親にもエージェントにも効く
- 公式の文書「Prompt caching」（https://platform.claude.com/docs/en/build-with-claude/prompt-caching 。同じ日に読んだ）: キャッシュの読み直しは入力の 0.1 倍、1 時間のキャッシュの書き込みは 2 倍の値段。週の上限が、この比で数えられているかは、公開されていない
- 本物の記録（Claude Code 2.1.241 と 2.1.345。2026-12-12）: 使用量は、`type` が `assistant` の行の `message.usage` にある。同じ `message.id` の行が続く。エージェントの記録は `<親の記録の名前>/subagents/agent-<id>.jsonl`。立てた結果の行の `toolUseResult` に `agentId` と `resolvedModel` がある。終わったエージェントの記録は、報告（SubagentHandback）の結果の行で終わる

## 知識

- エージェントは、ツールを 1 回呼ぶたびに、そこまでの文脈を全部読み直す。消費は、立てた数ではなく「往復の数 × 文脈の大きさ」で増える。親も同じで、通知で起きるたびに親の文脈を全部読み直す
- 測った結果（1 つのセッションの 14 時間。20 本）: 消費の 81% がエージェントで、74% は、親と同じ一番上のモデルで立てた 9 本だった。その 9 本は、往復が 59〜247 回、文脈が 20 万〜60 万トークンまで育った。別のモデルで立てた 11 本は、往復が 9〜53 回、文脈が約 10 万トークンで、合わせて 7% だった
- 大きくなった原因は 4 つ。バグの重さを難易度と読み替えて、重いバグの担当を全部、親と同じモデルで立てた。1 本に大きい作業を持たせて、往復を 100 回より多く重ねさせた。終わったエージェントを起こして、育った文脈を往復のたびに読み直させた。リポジトリ全体の検査を、担当ごとに回させた
- 文で「節約する」と書いても、立てる数は減らなかった。数を機械で数えて、呼び出しの前に止める
- エフォートを省いたエージェントは、親と同じモデルなら、親のエフォート（max でも）で動く。model と effort は、省かせない
- 使えない場合と限界: 重みは値段の比を写した物差しで、週の上限の数え方そのものではない。モデルの値段の差は入れていない。子のセッションの中の消費は、親の記録に無いので数えられない（立てた数だけを数える）。記録の形が変わると、数えられなくなる（数えられないときは、止めない）

## アルゴリズム

数える（`agent_cost.py`）:

1. 記録の行のうち、`"usage"` の語がある行だけを JSON として読む。`type` が `assistant` で、モデルが `<synthetic>` でない行を使う
2. 同じ `message.id` の行は 1 回の往復とし、出力の一番大きい行を使う
3. 往復ごとに、入力・書き込み・読み直し・出力を足す。最後の往復の、入力と書き込みと読み直しの合計を、今の文脈の大きさとする
4. 立てた数は、親の記録の Agent の呼び出しと、`agentId` のある結果の行を、ツールの ID で突き合わせて数える。子のセッションは、`create_session` の呼び出しを数える。道具の代わりの種類（`web-fetch` など）は数えない

止める（`agent_budget.py`。PreToolUse）:

1. 入力に `agent_id` があれば、エージェントの中。報告は通す。立てる呼び出しは止める。往復が上限に達したら 1 回だけ知らせ、片付けの分を過ぎたら止める
2. 親の Agent と `create_session`: この 24 時間に立てた数が上限なら止める。model か effort が無ければ止める。決まりから外れた値（opus でないモデル、high・xhigh・max、fork）は、プロンプトの「ユーザーの指定: 「…」」の言葉が、記録の、人が打った一言の中にあるときだけ通す
3. 親の SendMessage: 相手の記録が終わっていて（しばらく書かれておらず、最後が報告か、ツールを呼ばない答え）、文脈が上限より大きければ止める
4. 止めても、作業は止めない。立てられないときは、親が 1 件ずつ実装を続ける（`agent_gate.py` は、予算を上限と同じ理由として通す）

## 技術

- 場所: `.claude/skills/token-efficiency/scripts/agent_cost.py`（数える）、`.claude/skills/token-efficiency/hooks/agent_budget.py`（止める）
- テスト: `.claude/skills/token-efficiency/scripts/test_agent_budget.py`（数え方、立てる、起こす、エージェントの中の 4 件）
- 使い方: `python3 .claude/skills/token-efficiency/scripts/agent_cost.py --hours 24`（親とエージェントごとの、往復・文脈・読み直し・出力・割合の表）
- 値: 24 時間に 6 本、1 本の往復は 40 回と片付けの 8 回、起こしてよい文脈は 8 万トークン（私の推測。`agent_cost.py` の先頭）。サブの値は、opus の low（ユーザーの決まり。`feedback-session` の `references/models.md` の表）

## 実装

- `.claude/settings.json` と `repo-bootstrap` の `templates/settings.json` の PreToolUse に、matcher `*` で登録した（親のほかの呼び出しは、何も読まずに通す）
- `auto-dev` の `agents.py` は、バグの重さを難易度に読み替えず、計画の本数に予算の残りを入れる。`agent_gate.py` は、理由が予算のサイクルを、親が自分で実装したターンでだけ通す
- `bug-squad` の `squad.py` と `feedback-session` の `fanout.py` のプロンプトから、リポジトリ全体の検査を外した（親が取り込んだあとに 1 回通す）
- 本物の記録に当てた（2026-12-12）: 24 時間に 20 本を立てたセッションで、次の Agent の呼び出しが 1 行で止まった。ユーザーの言葉の照合は、人が打った一言で真、AI の文の中だけにある言葉で偽になった
- 確かめていない: エージェントの中の呼び出しで、フックが実際に動くところ（エージェントを立てて試していない。入力に `agent_id` が入ることは、文書で読んだだけ）
