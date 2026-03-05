#!/bin/bash

# --- 設定 ---
source /home/user/MCBE/Scripts/config.sh
cd $REPO_DIR

LOCK_FILE="/tmp/mcbe_watchdog.lock" # 通知済みかどうかのフラグファイル
# ------------

# サーバープロセス(bedrock_server)が動いているかチェック
if ! pgrep -f "bedrock_server" > /dev/null; then
    
    # 【サーバー停止中】
    
    # すでに通知済みフラグがあるか確認
    if [ -f "$LOCK_FILE" ]; then
        # すでに通知済みなので何もしない
        exit 0
    fi

    # --- まだ通知していない場合のみ実行 ---
    
    echo "[Alert] Server is down!"
    
    # Discordに通知
    $SCRIPT_DIR/discord_send.sh "$WEBHOOK_URL" "⚠️ **緊急事態**\nサーバー停止を検知しました。\n至急確認してください。" 15548997
    
    # 「通知済みフラグ」を作成（これで次は通知されない）
    touch "$LOCK_FILE"

else
    # 【サーバー稼働中】
    
    # もし「停止フラグ」が残っていたら削除する（復旧判定）
    if [ -f "$LOCK_FILE" ]; then
        rm "$LOCK_FILE"
        echo "Server recovered. Lock file removed."        
    fi
    
    echo "Server is running..."
fi