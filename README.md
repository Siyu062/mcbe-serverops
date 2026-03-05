# mcbe-serverops
Raspberry Pi上で稼働するMinecraft Bedrock Edition (MCBE) サーバーを、Discordから監視・操作・自動バックアップするための運用管理システム。

## 📝 概要 (Overview)
友人（10人以下）とのマルチプレイ用サーバーを安定して運用するために開発しました。

## 主機能
* **🎮 Discord Bot UI (Python):** `/panel` コマンドで、サーバー状態やRaspberry Piのリソース（CPU温度、メモリ等）を確認できる操作パネルを表示。
  * 管理者権限を持つユーザーのみが実行できる再起動やバックアップ機能。
* **🛡️ 死活監視と自動復旧 (Bash):**
  * `watchdog.sh` によりプロセスを監視し、ダウン時にDiscordへ緊急アラートを送信。
* **📦 Gitベースの自動バックアップ (Bash):**
  * ワールドデータをGitでバージョン管理し、定期的にリモートリポジトリへPush。
  * バックアップの所要時間、容量、ディスク使用率をDiscordへリッチテキストで報告。
* **🔍 リアルタイムログ監視 (Bash):**
  * サーバーログをリアルタイムで監視し、エラーやクラッシュ検知時に即座に通知。

## 使用技術・環境 (Tech Stack)
* **ハードウェア:** Raspberry Pi 4B (Ubuntu / Raspberry Pi OS)
* **インフラストラクチャ:** Linux (cron, screen, psutil)
* **バックエンド:** Python, Bash Script
* **API・ライブラリ:** `discord.py`, Discord Webhooks
* **バージョン管理:** Git, GitHub

## 📂 ディレクトリ構成 (Directory Structure)
```text
.
├── discord_bot.py       # Discord Botのメインプログラム
├── start_mc.sh          # サーバー起動用スクリプト
├── watchdog.sh          # プロセス死活監視スクリプト（cronで定期実行）
├── monitor_logs.sh      # エラーログのリアルタイム監視
├── backup*.sh           # Gitを用いたバックアップ実行スクリプト群
├── discord_send.sh      # Webhook経由でのメッセージ送信共通処理
├── .env.sample          # Python用環境変数のひな形
└── config.sh.sample     # Bash用設定変数のひな形