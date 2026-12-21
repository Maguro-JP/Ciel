# スキルを、Claude Code のほかの AI のツールでも使えるようにする（.agents/skills のリンクと AGENTS.md の節）

- 日付: 2026-12-12
- 語: Codex,Gemini CLI,Copilot,AGENTS.md,Agent Skills,SKILL.md,.agents/skills,リンク,symlink,ほかの AI,スキルの置き場

## 情報

- Codex の公式の文書（https://developers.openai.com/codex/skills 。2026-12-12 に読んだ）: 「For repositories, Codex scans `.agents/skills` in every directory from your current working directory up to the repository root.」「Codex supports symlinked skill folders and follows the symlink target when scanning these locations.」
- Gemini CLI の文書（https://geminicli.com/docs/cli/skills 。同じ日に読んだ）: ワークスペースのスキルは `.gemini/skills/` か、別名の `.agents/skills/` に置く。別名の側が優先される
- GitHub Copilot の文書（https://docs.github.com/en/copilot/concepts/agents/about-agent-skills 。同じ日に読んだ）: プロジェクトのスキルは `.github/skills`、`.claude/skills`、`.agents/skills` のどれかに置く
- Agent Skills の文書（https://agentskills.io/specification と https://agentskills.io/client-implementation/adding-skills-support 。同じ日に読んだ）: `name` は 64 文字まで、小文字の英数字とハイフンで、親のディレクトリの名前と同じにする。`description` は 1024 文字まで。`.agents/skills/` が、ツールをまたぐ置き場として広く使われている
- Claude Code の文書（https://code.claude.com/docs/en/skills 。同じ日に読んだ）: `.agents/skills` の語は無い
- 手元で数えた（同じ日）: このリポジトリのスキルは 46 本。名前がディレクトリと違う物は無く、description は最大 462 文字で、決まりに収まっている

## 知識

- スキルの形（`name` と `description` の付いた `SKILL.md`）は、ツールの間で共通になっている。違うのは、探す置き場だけ
- `.agents/skills` に見せれば、Codex と Gemini CLI が自分で見つける。Copilot は `.claude/skills` をそのまま読む
- 写しを置くと、元と食い違い、Copilot には同じ名前のスキルが 2 つ見える。リンクにすれば、元は 1 つのままになる
- スキルを自分で見つけないツールにも届くように、そのツールが最初に読む `AGENTS.md` に、決まり（`CLAUDE.md`）とスキルの置き場と一覧を書く
- 使えない場合と限界: リンクを作れない所（Windows で、git の `core.symlinks` が false）では、リンクは、行き先を書いた小さいファイルになる。フック（検査とゲート）は、Claude Code でしか動かないので、ほかのツールは、出す前の検査を自分で動かす。ほかのツールで実際にスキルが読まれるところは、動かして確かめていない（文書で読んだだけ）

## アルゴリズム

1. `.claude/skills/*/SKILL.md` のうち、`name` と `description` があり、`name` がディレクトリの名前と同じ物を集める
2. 1 本ごとに、`.agents/skills/<名前>` を見る。正しい行き先のリンクなら、そのまま。別の行き先のリンクなら、作り直す。リンクでない物なら、触らない。無ければ、`../../.claude/skills/<名前>` へのリンクを作る
3. `.agents/skills` の中の、`../../.claude/skills/` へのリンクで、1 の集まりに無い名前の物を消す
4. `AGENTS.md` の、マークの付いた節を作り直す。節が無ければ最後に足し、ファイルが無ければ作る。マークの外は変えない
5. 見るだけのときは、2〜4 で変わる物があれば終了コード 1 にする

## 技術

- 場所: `.claude/skills/skill-sync/scripts/other_tools.py`
- テスト: `.claude/skills/skill-sync/scripts/test_other_tools.py`（リンクを通して読める、自分で置いた物に触らない、古いリンクを消す、マークの外を変えない、2 回目は変えない）
- 使い方: `python3 .claude/skills/skill-sync/scripts/other_tools.py --apply`

## 実装

- `skill-sync` の `sync.py --apply` が、コピーのあとに動かす（配った先のリポジトリにも、リンクと節が入る）
- このリポジトリに当てた（2026-12-12）: リンクが 46 本でき、リンクを通して `SKILL.md` が読めた。`AGENTS.md` に節が入り、2 回目は「同じ」になった
- 確かめていない: Codex、Gemini CLI、Copilot が、このリンクから実際にスキルを読むところ（どのツールも、この環境に入っていない）
