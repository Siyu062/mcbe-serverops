#!/bin/bash

source /home/user/MCBE/Scripts/config.sh
cd $REPO_DIR

# 監視対象のログファイルが存在することを確認
touch $LOG_FILE

# ログをリアルタイム監視
tail -n 0 -F "$LOG_FILE" | while read line; do

    # エラー検知 (Error, Crash, Fail などの単語が含まれる場合)
    if echo "$line" | grep -Ei "Error|Crash|Fail|Exception"; then
        $SCRIPT_DIR/discord_send.sh "$WEBHOOK_URL" "⚠️ **エラー検知**\n\`\`\`$line\`\`\`" 15548997
    fi

    # プレイヤーの入退室やサーバー起動 (Player, started などの単語)
    if echo "$line" | grep -Ei "Player connected|Player disconnected|Server started"; then
        $SCRIPT_DIR/discord_send.sh "$WEBHOOK_URL" "ℹ️ **ログ**\n$line" 5763719
    fi

done