#!/bin/bash

source /home/user/MCBE/Scripts/config.sh
cd $REPO_DIR

cd ~/MCBE/minecraft
mkdir -p logs

# 強制的に起動通知を送る
$SCRIPT_DIR/discord_send.sh "$WEBHOOK_URL" "🚀 **サーバー起動プロセスが開始されました**" 3447003

# 起動コマンド（ここはそのまま）
LD_LIBRARY_PATH=. box64 ./bedrock_server | tee logs/latest.log