#!/bin/bash

# 引数: $1=WebhookURL, $2=メッセージ, $3=色(任意, デフォルトは黒)

WEBHOOK_URL=$1
MESSAGE=$2
COLOR=${3:-0} # デフォルトは黒

# JSONペイロードの作成
PAYLOAD=$(cat <<EOF
{
  "embeds": [{
    "description": "$MESSAGE",
    "color": $COLOR
  }]
}
EOF
)

# Discordに送信
curl -H "Content-Type: application/json" -X POST -d "$PAYLOAD" "$WEBHOOK_URL"