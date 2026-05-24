#!/bin/bash
# run-frontend.sh - 启动 Frontend 服务

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$PROJECT_DIR/frontend"

echo "🚀 启动 Frontend 服务 (http://localhost:10202)"

# 清理占用端口的进程
echo "清理端口 10202..."
lsof -ti :10202 | xargs kill -9 2>/dev/null || true
sleep 2

# 验证端口已释放
if lsof -i :10202 -sTCP:LISTEN > /dev/null 2>&1; then
    echo "❌ 端口 10202 仍被占用"
    lsof -i :10202 -sTCP:LISTEN
    exit 1
fi

# 启动 Frontend（前台运行）
cd "$FRONTEND_DIR"
npm run dev
