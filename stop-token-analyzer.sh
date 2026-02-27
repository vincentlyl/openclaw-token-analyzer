#!/bin/bash
# Token Analyzer 停止脚本

echo "🛑 停止 Token Analyzer..."

PID=$(lsof -Pi :5099 -sTCP:LISTEN -t 2>/dev/null)

if [ -z "$PID" ]; then
    echo "ℹ️  Token Analyzer 未在运行"
    exit 0
fi

kill $PID

sleep 1

# 确认已停止
if lsof -Pi :5099 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  进程未响应，强制终止..."
    kill -9 $PID
fi

echo "✅ Token Analyzer 已停止"
