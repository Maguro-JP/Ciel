#!/usr/bin/env python3
"""handoff-talk のテストが共に使う部品。一時のディレクトリに、bare のリポジトリ（hub）と clone を作る。

本物のリモートには何も送らない。手元の記録（HANDOFF_TALK_STATE）とホームも一時のディレクトリに向ける
（テストが、本物の ~/.claude/state と、content-audit の名前の一覧を読み書きしないため）。
"""

import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
HOOKS = SCRIPTS.parent / "hooks"
BRANCH = "claude/handoff-talk"


def g(repo, *args, env=None, check=True) -> str:
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=e)
    if check and r.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout.strip()


def make_hub(root: Path, name: str = "hub") -> Path:
    hub = root / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(hub)], check=True)
    return hub


def make_clone(root: Path, hub: Path, name: str, depth: int = 0) -> Path:
    repo = root / name
    cmd = ["git", "clone", "-q"] + ([f"--depth={depth}", f"file://{hub}"] if depth else [str(hub)]) + [str(repo)]
    subprocess.run(cmd, check=True, capture_output=True)
    g(repo, "config", "user.name", "t")
    g(repo, "config", "user.email", "t@example.invalid")
    return repo


def seed(repo: Path, text: str = "x\n") -> None:
    """main に最初のコミットを作って push する。"""
    (repo / "f.txt").write_text(text, encoding="utf-8")
    g(repo, "add", "f.txt")
    g(repo, "commit", "-q", "-m", "init")
    g(repo, "push", "-q", "origin", "HEAD:main")


def env_for(root: Path, **extra) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith(("HANDOFF_TALK_", "CLAUDE_CODE_SESSION", "CONTENT_AUDIT"))}
    e.update({"HANDOFF_TALK_STATE": str(root / "state"), "HANDOFF_TALK_VISIBILITY": "public", "HOME": str(root / "home"),
              "CLAUDE_GATES_STATE": str(root / "gates"), "FOLLOW_INSTRUCTIONS_STATE": str(root / "directives"),
              "PYTHONIOENCODING": "utf-8"})
    (root / "home").mkdir(exist_ok=True)
    names = root / "names.txt"  # 非公開の名前の一覧。無い所では、public のリポジトリに自由な文を出さない（その道は without_names で確かめる）
    names.write_text("zz-private-example\n", encoding="utf-8")
    e["CONTENT_AUDIT_NAMES"] = str(names)
    e.update({k: str(v) for k, v in extra.items()})
    return e


def without_names(env: dict) -> dict:
    """非公開の名前の一覧が無いコンテナの環境（新しいコンテナは、こうなっている）。"""
    return {k: v for k, v in env.items() if k != "CONTENT_AUDIT_NAMES"}


def run(script: str, repo: Path, session: str, *args, env: dict, stdin: str = ""):
    """talk.py か handoff.py を動かす。(終了コード, 標準出力, 標準エラー)。session が空なら、名乗りを渡さずに動かす。"""
    cmd = [sys.executable, str(SCRIPTS / script), "--root", str(repo)] + (["--session", session] if session else []) + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, input=stdin, timeout=120)
    return r.returncode, r.stdout, r.stderr


def hook(name: str, repo: Path, event: dict, env: dict):
    """フックを、本物に近い入力（JSON を標準入力で渡す）で動かす。作業ディレクトリは、リポジトリの根。"""
    import json
    r = subprocess.run([sys.executable, str(HOOKS / name)], input=json.dumps(event, ensure_ascii=False), capture_output=True,
                       text=True, env=env, cwd=str(repo), timeout=60)
    return r.returncode, r.stdout, r.stderr


def hub_files(hub: Path) -> list:
    r = subprocess.run(["git", "-C", str(hub), "ls-tree", "-r", "--name-only", BRANCH], capture_output=True, text=True)
    return r.stdout.split() if r.returncode == 0 else []


def hub_text(hub: Path, path: str) -> str:
    return g(hub, "show", f"{BRANCH}:{path}")


def snapshot(repo: Path) -> tuple:
    """作業の木・HEAD・index が変わっていないかを比べるための写し。"""
    return (g(repo, "rev-parse", "HEAD"), g(repo, "symbolic-ref", "HEAD"), g(repo, "status", "--porcelain"),
            g(repo, "branch", "--list"), g(repo, "ls-files", "-s"), sorted(p.name for p in repo.iterdir()),
            (repo / ".git" / "FETCH_HEAD").exists())


@contextmanager
def environ(env: dict):
    """このプロセスの環境変数を、テストの物に入れ替える（モジュールを直に呼ぶテストが、本物の置き場を読み書きしないため）。"""
    old = dict(os.environ)
    os.environ.clear()
    os.environ.update(env)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(old)
