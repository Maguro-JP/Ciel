#!/usr/bin/env python3
"""リポジトリのテストのファイル（test_*.py）を、1 本ずつ別の処理で動かす。

テストは、動かさなければ守りにならない。CI がどれも動かしていなかったので、テストが落ちても、だれも気づけなかった。
同じ名前のファイル（test_hooks.py）が複数のスキルにあるので、ディレクトリ全体を 1 つの処理に集めると衝突する。
1 本ずつ別の処理にし、precheck.py と同じ形（python3 -I <ファイル>）で動かす。手元で通った物が CI で別の結果にならないようにする。
1 本が落ちても残りを動かし、落ちた 1 本でも全体を落とす。1 本も見つからないときは、通ったことにしない。
時間切れのときと、実行役が止められたとき（CI の取り消し、Ctrl-C）は、動かしていたテストを、その子ごと止める。

使い方: python3 scripts/run-tests.py [--root <リポジトリ>] [--timeout <秒>] [--list]
--list は、動かすファイルを 1 行に 1 本ずつ出すだけで、動かさない（precheck.py が、CI と同じ集まりを動かすために読む）。
"""

import argparse
import contextlib
import os
import signal
import subprocess
import sys
import time
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAIL = 80  # 落ちたテストの出力は、終わりのこの行数だけを出す（原因は終わりにある）


def test_files(root: Path):
    """git が知っているファイルと、まだ add していないファイルから、テストのファイルを拾う。.gitignore の場所は拾わない。"""
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return None, r.stderr.strip()
    names = sorted({n for n in r.stdout.split("\0") if n and fnmatch(Path(n).name, "test_*.py") and (root / n).is_file()})
    return names, ""


def stop_group(proc: subprocess.Popen) -> None:
    """テストの処理を、それが起こした子ごと止める。"""
    with contextlib.suppress(ProcessLookupError):  # もう終わっている
        if os.name == "posix":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()


def stopped(signum, _frame):
    # 動かしているテストは、run_one の finally が止める。残すと、実行役が居なくなったあとも裏で動き続ける
    raise SystemExit(128 + signum)


def run_one(root: Path, name: str, timeout: int):
    start = time.monotonic()
    # テストを、自分だけの処理のまとまりで始める。止めるときに、テストが起こした子まで届かせるため
    proc = subprocess.Popen([sys.executable, "-I", name], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", start_new_session=os.name == "posix")
    try:
        out, _ = proc.communicate(timeout=timeout)
        code = proc.returncode
    except subprocess.TimeoutExpired:
        stop_group(proc)
        out, _ = proc.communicate()
        code, out = -1, (out or "") + f"\n{timeout} 秒で終わらないので止めた\n"
    finally:
        if proc.poll() is None:  # 時間切れのほかで抜けた（実行役が止められた）
            stop_group(proc)
            proc.wait()
    return code, out, time.monotonic() - start


def main() -> int:
    ap = argparse.ArgumentParser(description="テストのファイルを 1 本ずつ別の処理で動かす")
    ap.add_argument("--root", default=str(ROOT), help="リポジトリの場所（既定はこのスクリプトのあるリポジトリ）")
    ap.add_argument("--timeout", type=int, default=300, help="1 本を止めるまでの秒数（既定は 300）")
    ap.add_argument("--list", action="store_true", help="動かすファイルを並べるだけで、動かさない")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    names, why = test_files(root)
    if names is None:
        print(f"テストのファイルを探せない（git ls-files が失敗した: {why}）", file=sys.stderr)
        return 2
    if not names:
        print(f"テストのファイル（test_*.py）が {root} に 1 本も無い。通ったことにしない", file=sys.stderr)
        return 2
    if args.list:
        print("\n".join(names))
        return 0

    for sig in (signal.SIGINT, signal.SIGTERM, getattr(signal, "SIGHUP", None)):
        if sig is not None:
            signal.signal(sig, stopped)
    failed = []
    began = time.monotonic()
    for name in names:
        code, out, took = run_one(root, name, args.timeout)
        print(f"  {'OK' if code == 0 else 'NG'}  {took:5.1f} 秒  {name}", flush=True)
        if code != 0:
            failed.append(name)
            lines = out.rstrip("\n").splitlines()
            for ln in lines[-TAIL:]:
                print(f"      {ln}")
            sys.stdout.flush()
    if failed:
        print("落ちたテスト:")
        for name in failed:
            print(f"  {name}")
    print(f"テスト {len(names)} 本  落ちた {len(failed)}  {time.monotonic() - began:.1f} 秒")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
