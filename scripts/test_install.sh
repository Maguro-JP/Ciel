#!/usr/bin/env bash
# install.sh の行き先解決の回帰試験（Ciel #11）。
#
# 引用符付きで渡された '~/' はシェルが展開しないため、install.sh 側で
# $HOME に広げなければならない。広げないと文字どおり '~' という名前の
# ディレクトリが作られ、効かない場所に置かれてしまう。
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
INSTALL="$SCRIPT_DIR/install.sh"

# 試験に使うスキルはツリーに実在する最初のもの。
SKILL="$(ls "$REPO_ROOT/.claude/skills" | head -n 1)"
[ -n "$SKILL" ] || { echo "スキルが見つかりません" >&2; exit 1; }

WORK="$(mktemp -d)"
FAKE_HOME="$WORK/home"
CALLER="$WORK/caller"
mkdir -p "$FAKE_HOME" "$CALLER"

TILDE_PREEXISTED=0
[ -e "$REPO_ROOT/~" ] && TILDE_PREEXISTED=1
cleanup() {
  rm -rf "$WORK"
  # 試験が作ったリテラル '~' ディレクトリだけを片付ける。
  if [ "$TILDE_PREEXISTED" -eq 0 ]; then rm -rf "$REPO_ROOT/~"; fi
}
trap cleanup EXIT

fails=0
check_dir() { # $1: 説明, $2: 存在すべきパス
  if [ -d "$2" ]; then
    echo "  ok   $1"
  else
    echo "  NG   $1 (無い: $2)"
    fails=$((fails+1))
  fi
}
check_absent() { # $1: 説明, $2: 存在してはいけないパス
  if [ -e "$2" ]; then
    echo "  NG   $1 (出来てしまった: $2)"
    fails=$((fails+1))
  else
    echo "  ok   $1"
  fi
}

run_install() { # $1: 行き先（引用符付きで渡す＝展開は install.sh の仕事）
  (cd "$CALLER" && HOME="$FAKE_HOME" bash "$INSTALL" "$SKILL" "$1" >/dev/null)
}

echo "== 引用符付きチルダ =="
run_install '~/'
check_dir "'~/' は \$HOME に置く" "$FAKE_HOME/.claude/skills/$SKILL"
check_absent "リポジトリに '~' ディレクトリを作らない" "$REPO_ROOT/~"
check_absent "呼び出し元に '~' ディレクトリを作らない" "$CALLER/~"

rm -rf "$FAKE_HOME/.claude"
run_install '~'
check_dir "'~' は \$HOME に置く" "$FAKE_HOME/.claude/skills/$SKILL"
check_absent "リポジトリに '~' ディレクトリを作らない" "$REPO_ROOT/~"

rm -rf "$FAKE_HOME/.claude" "$FAKE_HOME/sub"
run_install '~/sub'
check_dir "'~/sub' は \$HOME/sub に置く" "$FAKE_HOME/sub/.claude/skills/$SKILL"

echo "== 従来の行き先（壊していないこと） =="
ABS="$WORK/absdest"
run_install "$ABS"
check_dir "絶対パスはそのまま" "$ABS/.claude/skills/$SKILL"

run_install "reldest"
check_dir "相対パスは呼び出し元基準" "$CALLER/reldest/.claude/skills/$SKILL"

echo "== 空白を含む行き先とスクリプトの権限 =="
SPACED="$WORK/Work Projects"
# 実在する実行スクリプト付きのスキルで、コピーだけの部分成功を合格にしない。
if (cd "$CALLER" && HOME="$FAKE_HOME" bash "$INSTALL" research-to-tech "$SPACED" >/dev/null); then
  echo "  ok   空白を含む行き先へのインストールが成功"
else
  echo "  NG   空白を含む行き先へのインストールが失敗"
  fails=$((fails+1))
fi
check_dir "空白を保ってスキルを置く" "$SPACED/.claude/skills/research-to-tech"
if [ ! -x "$SPACED/.claude/skills/research-to-tech/scripts/knowledge.py" ]; then
  echo "  NG   置いたスクリプトを実行できない"
  fails=$((fails+1))
fi

if [ "$fails" -gt 0 ]; then
  echo "NG: $fails 件失敗"
  exit 1
fi
echo "OK: 全部合格"
