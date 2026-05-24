#!/bin/bash
# run-backend.sh - 启动 Backend 服务

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "🚀 启动 Backend 服务 (http://localhost:10201)"

# 清理占用端口的进程
echo "清理端口 10201..."
lsof -ti :10201 | xargs kill -9 2>/dev/null || true
sleep 2

# 验证端口已释放
if lsof -i :10201 -sTCP:LISTEN > /dev/null 2>&1; then
    echo "❌ 端口 10201 仍被占用"
    lsof -i :10201 -sTCP:LISTEN
    exit 1
fi

# 启动 Backend（前台运行）
cd "$BACKEND_DIR"
uv run uvicorn agent_server.main:app --host 0.0.0.0 --port 10201
