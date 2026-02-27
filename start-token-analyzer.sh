#!/bin/bash
# Token Analyzer 启动脚本

cd ~/.openclaw/workspace

# 检查是否已经在运行
if lsof -Pi :5099 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  Token Analyzer 已经在运行"
    echo "🌐 访问: http://localhost:5099"
    exit 0
fi

# 启动服务器
echo "🚀 启动 Token Analyzer..."
python3 token-analyzer-server.py > /tmp/token-analyzer.log 2>&1 &

# 等待启动
sleep 2

# 检查是否成功启动
if lsof -Pi :5099 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "✅ Token Analyzer 已启动"
    echo "🌐 访问: http://localhost:5099"
    echo "📋 日志: tail -f /tmp/token-analyzer.log"
else
    echo "❌ 启动失败，检查日志:"
    tail -20 /tmp/token-analyzer.log
    exit 1
fi
