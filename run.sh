#!/bin/bash
# run.sh - 启动 Video Editor Agent 服务

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

echo "🚀 启动 Video Editor Agent 服务"
echo "=================================="

# 检查 .env 文件
if [ ! -f "$BACKEND_DIR/.env" ]; then
    echo "❌ .env 文件不存在，请先运行 ./init.sh 或手动创建 backend/.env"
    exit 1
fi

echo "✅ 配置文件检查通过"

# 清理之前的进程
echo "🧹 清理之前的进程..."
pkill -f "uvicorn agent_server.main:app" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
sleep 1

# 启动 Backend
echo ""
echo "📡 启动 Backend 服务 (http://localhost:10201)..."
cd "$BACKEND_DIR"
uv run uvicorn agent_server.main:app --host 0.0.0.0 --port 10201 --reload > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend 已启动 (PID: $BACKEND_PID)"

# 等待 Backend 启动
sleep 2

# 启动 Frontend
echo ""
echo "🎨 启动 Frontend 服务 (http://localhost:10202)..."
cd "$FRONTEND_DIR"
npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ Frontend 已启动 (PID: $FRONTEND_PID)"

echo ""
echo "=================================="
echo "✨ 服务启动完成！"
echo ""
echo "访问地址："
echo "  - Frontend: http://localhost:10202"
echo "  - Backend API: http://localhost:10201/docs"
echo "  - Backend Health: http://localhost:10201/api/health"
echo ""
echo "查看日志："
echo "  - Backend: tail -f /tmp/backend.log"
echo "  - Frontend: tail -f /tmp/frontend.log"
echo ""
echo "停止服务："
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo "  或运行: pkill -f 'uvicorn|vite'"
echo "=================================="

# 保持脚本运行
wait
