#!/usr/bin/env python3
"""Stop フック: 原因を調べずに、先延ばしの形（見送る、任せる、次の回）で終える返答を差し戻す。

うまくいかない所、止められた所、分からない所に当たると、原因を調べる前に「任せる」「次の回」と書いて終える癖がある。
多くは、原因を調べればその回で直せる。そこで、最後の人の発言から後の返答の文に先延ばしの形の語
（references/defer-words.txt）がある行があり、同じ範囲に「🔵 原因: <10 文字以上>」の行が無いときだけ止める。
人が先延ばしを指示したターン（あとでいい、次でいい、見送って、任せる）は止めない。
コードの囲み、行の中のコード、引用（> の行）は見ない。ツールの結果は返答の文ではないので見ない。
同じ返答は 2 回続けて差し戻さない（stop_hook_active と、差し戻した文の控え。置き場は _cs.py の COMMON_SENSE_STATE）。

環境変数:
  COMMON_SENSE_OFF=1   止める
"""

import hashlib
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _cs  # noqa: E402

WORDS_FILE = Path(__file__).resolve().parent.parent / "references" / "defer-words.txt"
CAUSE = re.compile(r"^\s*(?:[^\w\s]{1,3}\s*)?原因[:：]\s*(\S.{9,})", re.M)
ASKED = re.compile(r"あとでいい|後でいい|次でいい|見送って|任せる")


def words() -> list:
    try:
        rows = WORDS_FILE.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [w.strip() for w in rows if w.strip() and not w.strip().startswith("#")]


def defer_lines(text: str, ws: list) -> list:
    """先延ばしの形の語を含む行。コードの囲み、行の中のコード、引用は落とす。"""
    text = re.sub(r"```.*?```", "\n", text, flags=re.S)
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(">"):
            continue
        body = re.sub(r"`[^`\n]*`", " ", s)
        if any(w in body for w in ws):
            out.append(s)
    return out


def main() -> int:
    if _cs.off():
        return 0
    d = _cs.read_event()
    path = d.get("transcript_path")
    if d.get("stop_hook_active") or not isinstance(path, str) or not os.path.isfile(path):
        return 0
    try:
        turns = _cs.last_turns(path, 1)
    except OSError:
        return 0
    if not turns:
        return 0
    turn = turns[-1]
    texts = "\n".join(t for _, t in turn["texts"])
    last = d.get("last_assistant_message")
    if isinstance(last, str) and last.strip() and last.strip() not in texts:
        texts += "\n" + last
    if not texts.strip() or ASKED.search(turn["prompt"]) or CAUSE.search(texts):
        return 0
    found = defer_lines(texts, words())
    if not found:
        return 0
    key = hashlib.sha256(texts.encode("utf-8")).hexdigest()
    sid = d.get("session_id")
    if _cs.load(sid, "defer").get("last") == key:
        return 0
    _cs.save(sid, "defer", {"last": key})
    print(f"先延ばしの形の行が {len(found)} 行ある（「{found[0][:30]}」）。原因を調べて直すか、直せない理由"
          "（分かった原因、層の名前、試した経路、次に要る一手）を「🔵 原因:」で 1 行書く（common-sense）", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
