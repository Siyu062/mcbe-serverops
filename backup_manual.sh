#!/bin/bash

# --- 設定エリア -----------------------
source /home/user/MCBE/Scripts/config.sh
cd $REPO_DIR
# ------------------------------------

# 引数でメモを受け取る（なければ「手動バックアップ」とする）
MEMO=${1:-"手動バックアップ"}

# 計測開始
START_TIME=$(date +%s)
DATE_STR=$(date "+%Y/%m/%d %H:%M:%S")

cd $REPO_DIR

# 1. オートセーブ停止
screen -S mcbe -p 0 -X stuff "save hold^M"
sleep 5

# 2. Git操作
git add .
# コミットメッセージにメモを含める
git commit -m "Manual: $MEMO ($DATE_STR)"

# Push実行と結果判定
if git push origin main; then
    STATUS="✅ **成功**"
    COLOR=5763719 # 緑
else
    STATUS="⛔ **失敗**"
    COLOR=15548997 # 赤
fi

# 3. オートセーブ再開
screen -S mcbe -p 0 -X stuff "save resume^M"

# --- 詳細情報の取得 ---
END_TIME=$(date +%s)
ELAPSED=$((END_TIME - START_TIME))

# ワールドフォルダのサイズ取得（worldsフォルダのみ）
WORLD_SIZE=$(du -sh worlds | awk '{print $1}')

# ディスク使用率の取得（ルートディレクトリ）
DISK_USAGE=$(df -h / | tail -1 | awk '{print $5}')

# コミットハッシュ
COMMIT_ID=$(git rev-parse --short HEAD)

# --- Discordメッセージ ---
MESSAGE="**🛠️ 臨時バックアップ報告**\n"
MESSAGE+="------------------------\n"
MESSAGE+="**メモ**: \`$MEMO\`\n" # ←ここが重要
MESSAGE+="------------------------\n"
MESSAGE+="**結果**: $STATUS\n"
MESSAGE+="**日時**: $DATE_STR\n"
MESSAGE+="**所要時間**: ${ELAPSED}秒\n"
MESSAGE+="**データ容量**: $WORLD_SIZE\n"
MESSAGE+="**ディスク使用率**: $DISK_USAGE\n"
MESSAGE+="**コミットID**: \`$COMMIT_ID\`\n"
MESSAGE+="------------------------"

# --- Discordへ送信 ---
$SCRIPT_DIR/discord_send.sh "$WEBHOOK_URL" "$MESSAGE" "$COLOR"
