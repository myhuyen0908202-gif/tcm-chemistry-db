#!/bin/bash
# TCM Database 管理脚本 — 启动/停止/状态/重启

LABEL="com.tcm-database"
TUNNEL_LABEL="com.tcm-tunnel"
URL_FILE="$HOME/Library/Logs/tcm-tunnel-url.txt"

case "${1:-status}" in
  start)
    echo "🚀 启动 TCM Database 服务..."
    launchctl load ~/Library/LaunchAgents/${LABEL}.plist
    sleep 2
    echo "🌐 启动公网隧道..."
    launchctl load ~/Library/LaunchAgents/${TUNNEL_LABEL}.plist
    sleep 5
    if [ -f "$URL_FILE" ]; then
      echo "📡 公网地址: $(cat $URL_FILE)"
    fi
    ;;
  stop)
    echo "🛑 停止 TCM Database 服务..."
    launchctl unload ~/Library/LaunchAgents/${TUNNEL_LABEL}.plist 2>/dev/null
    launchctl unload ~/Library/LaunchAgents/${LABEL}.plist 2>/dev/null
    echo "✅ 已停止"
    ;;
  restart)
    echo "🔄 重启 TCM Database 服务..."
    launchctl unload ~/Library/LaunchAgents/${TUNNEL_LABEL}.plist 2>/dev/null
    launchctl unload ~/Library/LaunchAgents/${LABEL}.plist 2>/dev/null
    sleep 2
    launchctl load ~/Library/LaunchAgents/${LABEL}.plist
    launchctl load ~/Library/LaunchAgents/${TUNNEL_LABEL}.plist
    sleep 8
    if [ -f "$URL_FILE" ]; then
      echo "📡 公网地址: $(cat $URL_FILE)"
    fi
    ;;
  status)
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  🏺 TCM Decoction Chemistry Database"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    # 本地服务状态
    if launchctl list | grep -q "${LABEL}"; then
      echo "  📡 本地服务: ✅ 运行中"
    else
      echo "  📡 本地服务: ❌ 未运行"
    fi

    # 隧道状态
    if launchctl list | grep -q "${TUNNEL_LABEL}"; then
      echo "  🌐 公网隧道: ✅ 运行中"
    else
      echo "  🌐 公网隧道: ❌ 未运行"
    fi

    echo ""
    echo "  ─────────── 访问地址 ───────────"
    echo "  🏠 本地访问: http://localhost:8000"
    echo "  🔧 管理后台: http://localhost:8000/admin"
    echo "  📡 API 接口: http://localhost:8000/api/v1/"

    if [ -f "$URL_FILE" ]; then
      PUBLIC_URL=$(cat "$URL_FILE")
      echo ""
      echo "  🌍 公网访问: $PUBLIC_URL"
      echo "  🔑 管理员账号: admin / admin123"
    fi

    echo ""
    echo "  ─────────── 最近日志 ───────────"
    tail -3 ~/Library/Logs/tcm-tunnel.log 2>/dev/null | grep "公网地址" | tail -1 || echo "  (等待隧道连接...)"
    echo ""
    ;;
  log)
    echo "📋 实时日志 (Ctrl+C 退出):"
    tail -f ~/Library/Logs/tcm-tunnel.log
    ;;
  url)
    if [ -f "$URL_FILE" ]; then
      echo "🌍 当前公网地址: $(cat $URL_FILE)"
    else
      echo "⏳ 等待隧道连接... (通常需要 10-30 秒)"
    fi
    ;;
  *)
    echo "用法: tcm {start|stop|restart|status|log|url}"
    echo ""
    echo "  start   - 启动服务"
    echo "  stop    - 停止服务"
    echo "  restart - 重启服务"
    echo "  status  - 查看状态"
    echo "  log     - 查看实时日志"
    echo "  url     - 查看公网地址"
    ;;
esac
