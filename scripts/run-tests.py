#!/usr/bin/env python3
"""リポジトリのテストのファイル（test_*.py）を、1 本ずつ別の処理で動かす。

テストは、動かさなければ守りにならない。CI がどれも動かしていなかったので、テストが落ちても、だれも気づけなかった。
同じ名前のファイル（test_hooks.py）が複数のスキルにあるので、ディレクトリ全体を 1 つの処理に集めると衝突する。
1 本ずつ別の処理にし、precheck.py と同じ形（python3 -I <ファイル>）で動かす。手元で通った物が CI で別の結果にならないようにする。
1 本が落ちても残りを動かし、落ちた 1 本でも全体を落とす。1 本も見つからないときは、通ったことにしない。

使い方: python3 scripts/run-tests.py [--root <リポジトリ>] [--timeout <秒>]
"""

import argparse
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


def run_one(root: Path, name: str, timeout: int):
    start = time.monotonic()
    try:
        r = subprocess.run([sys.executable, "-I", name], cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        code, out = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        parts = [p.decode("utf-8", "replace") if isinstance(p, bytes) else (p or "") for p in (e.stdout, e.stderr)]
        code, out = -1, "".join(parts) + f"\n{timeout} 秒で終わらないので止めた\n"
    return code, out, time.monotonic() - start


def main() -> int:
    ap = argparse.ArgumentParser(description="テストのファイルを 1 本ずつ別の処理で動かす")
    ap.add_argument("--root", default=str(ROOT), help="リポジトリの場所（既定はこのスクリプトのあるリポジトリ）")
    ap.add_argument("--timeout", type=int, default=300, help="1 本を止めるまでの秒数（既定は 300）")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    names, why = test_files(root)
    if names is None:
        print(f"テストのファイルを探せない（git ls-files が失敗した: {why}）", file=sys.stderr)
        return 2
    if not names:
        print(f"テストのファイル（test_*.py）が {root} に 1 本も無い。通ったことにしない", file=sys.stderr)
        return 2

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
