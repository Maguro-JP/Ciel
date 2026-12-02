#!/usr/bin/env python3
"""Stop フック: 担当の無い致命的・重いバグが帳簿にあるのに、担当を立てずに終えるのを差し戻す。

ユーザーの決まり: 不具合やバグの直しは確実に、そしてスピードで。一事象につき一人の担当を着けて直させる。
帳簿に書いただけでは、担当が着かないまま次のターンへ進む。担当の無い件が残っている間は、立てるまで終えさせない。

差し戻すのは、次が全部そろったとき。
  1. 帳簿（docs/reports/bugs.md）に、重さが致命的か重いで、状態が未修正で、担当の欄が空の節がある（squad.py の missing）
  2. このターンに、その節の番号を入れた Agent（Task）か create_session の呼び出しが無い（成功した呼び出しだけ数える）
  3. 返答に「🔵 担当: <着けない理由>」か、bug-first の「🔵 バグ: <理由>」の行が無い
  4. bug-first の bug_gate.py が、このターンを差し戻さない（同じターンに 2 行出さない。そのときは bug_gate.py の 1 行に任せる）
  5. 親から分けた子のセッションではない（担当とほかの子のプロンプトには「セッションやルーティンを作らない」がある）
stop_hook_active なら通す。帳簿、bug-first、common-sense（会話の記録の読み手）のどれかが無いリポジトリでは何もしない。

環境変数:
  BUG_SQUAD_OFF=1   止める（ユーザーが自分の手で入れます）
"""

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE.parent.parent / "bug-first" / "hooks"))

ESCAPE = re.compile(r"^\s*[❕🔵❗!✅❌🟡]\s*(?:担当|バグ)[:：]\s*\S", re.MULTILINE)
LAUNCH = re.compile(r"^(?:Agent|Task)$|create_session$")
CHILD = re.compile(r"セッションやルーティンを作らない|親のセッションから分けた")


def launched(turn: dict, need: list, call_text, done) -> set:
    """このターンに担当を立てた節の番号。呼び出しの入力（プロンプト、説明）に番号がある物だけ数える。"""
    got = set()
    for c in turn["calls"]:
        if not LAUNCH.search(c["name"]) or not done(turn, c):
            continue
        text = call_text(c)
        got.update(b["id"] for b in need if re.search(rf"(?<![\w-]){re.escape(b['id'])}(?!\d)", text))
    return got


def main() -> int:
    if os.environ.get("BUG_SQUAD_OFF") == "1":
        return 0
    try:
        import _bf
        import bug_gate
        import squad
    except ImportError:
        return 0  # bug-first が無いリポジトリでは、帳簿の形が分からない
    if squad.bugs is None:
        return 0
    d = _bf.read_event()
    path = d.get("transcript_path")
    if d.get("stop_hook_active") or not path or not os.path.isfile(path):
        return 0
    root = Path.cwd()  # 起動役（run.sh）がリポジトリの根に移してから動かす
    need = squad.missing(squad.load(root))
    if not need:
        return 0
    cs = _bf.cs()
    if cs is None:
        return 0
    try:
        turns = cs.last_turns(path, 1)
    except OSError:
        return 0
    if not turns:
        return 0
    turn = turns[-1]
    if CHILD.search(turn["prompt"]):
        return 0
    last = d.get("last_assistant_message")
    said = "\n".join(t for _, t in turn["texts"]) + "\n" + (last if isinstance(last, str) else "")
    if ESCAPE.search(said):
        return 0
    fatal = _bf.bugs.blocking_fatal(_bf.ledger_bugs(root))
    if fatal and not _bf.off() and bug_gate.other_edits(turn, root, fatal, cs.call_text):
        return 0  # bug_gate.py が差し戻すターン
    rest = [b for b in need if b["id"] not in launched(turn, need, cs.call_text, bug_gate.done)]
    if not rest:
        return 0
    more = f" ほか {len(rest) - 1} 件" if len(rest) > 1 else ""
    kind = "致命的な" if rest[0]["重さ"].startswith("致命的") else "重い"
    print(f"担当の無い{kind}バグ（{_bf.short(rest[0])}{more}）が帳簿にある。squad.py --prompts の 1 件 1 本を Agent（run_in_background、"
          "isolation: worktree）で立てて --assign で帳簿に書くか（立て済みなら --assign だけ）、「🔵 担当: <着けない理由>」を 1 行足す（bug-squad）", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
