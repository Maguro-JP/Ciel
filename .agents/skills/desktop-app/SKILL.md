---
name: desktop-app
description: "アプリを作る・直すとき、起動の仕方や機能の入口を決めるとき。「アプリにして」「ブラウザじゃなくて」「CLI じゃなくて GUI で」「ウィンドウで開いて」「Setup.exe」「デスクトップアプリ」と言われたとき、README の起動手順を書くときに使う。開発は CLI ではなく GUI、起動はブラウザではなくアプリのウィンドウで行う。ウェブの画面は pywebview や Tauri、Electron で包み、`webbrowser.open` と「URL を開いて」を残さない。フックがブラウザ起動と CLI の入口を見つける。ライブラリや内部のエンジンには使わない。"
---

<!-- Ciel: generated Codex entrypoint; do not edit -->

リポジトリのルートから `.claude/skills/desktop-app/SKILL.md` を読み、その作業手順を Codex で行う。参照資料やスクリプトの相対パスは `.claude/skills/desktop-app/` を基準に解決する。

Claude 専用のフック、ツール名、スラッシュコマンドは Codex で自動実行されない。相当する Codex の機能が使えるときだけ置き換え、必要なチェックは許可範囲内で明示的に行う。利用できない機能は未実施と報告する。このスキルは権限や承認を追加しない。
