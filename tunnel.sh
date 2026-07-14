#!/bin/bash
# TCM Database 公网隧道 — 使用 serveo.net 固定子域名
# 永久公网地址: https://tcm-chemistry-db.serveo.net
# 若注册失败则自动使用备用隧道

LOCAL_PORT="8000"
KEY_FILE="$HOME/.ssh/tcm_tunnel_key"
URL_FILE="$HOME/Library/Logs/tcm-tunnel-url.txt"
LOG_FILE="$HOME/Library/Logs/tcm-tunnel.log"
FIXED_DOMAIN="tcm-chemistry-db"
FIXED_URL="https://${FIXED_DOMAIN}.serveo.net"

# 生成 SSH 密钥（如果不存在）
if [ ! -f "$KEY_FILE" ]; then
    ssh-keygen -t ed25519 -f "$KEY_FILE" -N "" -C "tcm-tunnel" > /dev/null 2>&1
fi

# 将固定 URL 写入文件
echo "$FIXED_URL" > "$URL_FILE"

# 循环保持连接
while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🔄 连接隧道 (目标: ${FIXED_URL})..." >> "$LOG_FILE"

    # 尝试请求固定子域名（需要先注册 SSH 公钥）
    ssh -o StrictHostKeyChecking=accept-new \
        -o ServerAliveInterval=30 \
        -o ServerAliveCountMax=3 \
        -o ExitOnForwardFailure=yes \
        -o ConnectTimeout=15 \
        -i "$KEY_FILE" \
        -R ${FIXED_DOMAIN}:80:localhost:${LOCAL_PORT} \
        serveo.net 2>&1 | while IFS= read -r line; do
            echo "[$(date '+%H:%M:%S')] $line" >> "$LOG_FILE"
            # 提取实际分配的公网 URL
            if echo "$line" | grep -qE 'Forwarding HTTP traffic from https://'; then
                ACTUAL_URL=$(echo "$line" | grep -oE 'https://[a-zA-Z0-9._-]+' | head -1)
                echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ 当前URL: $ACTUAL_URL" >> "$LOG_FILE"
                # 如果分配的是随机域名（还没注册），保留备用 URL
                if echo "$ACTUAL_URL" | grep -q "serveousercontent.com"; then
                    echo "$ACTUAL_URL" > "$URL_FILE"
                    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️  固定子域名未注册，已使用随机域名。请先注册 SSH 公钥: https://console.serveo.net" >> "$LOG_FILE"
                fi
            fi
        done

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 隧道断开，3秒后重连..." >> "$LOG_FILE"
    sleep 3
done
